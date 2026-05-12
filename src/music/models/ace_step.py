"""
ACE-Step 1.5 music generation model with optional LoRA adapter.

This wraps the ACE-Step inference pipeline for use in our backend.
Supports both base model and LoRA-finetuned generation.
"""

import logging
import time
from dataclasses import dataclass
from pathlib import Path

from .base import BaseMusicModel, MusicGenerationParams, MusicGenerationResult

logger = logging.getLogger(__name__)


# Emotion-to-prompt mapping for Ukrainian folk context
EMOTION_PROMPT_MAP = {
    "joy": "A lively, upbeat Ukrainian folk song with bright energy, "
           "fast tempo, celebratory dance rhythm, accordion and bandura",
    "sadness": "A melancholic Ukrainian folk ballad with slow tempo, "
               "sorrowful female vocals, gentle bandura accompaniment",
    "anger": "An intense, powerful Ukrainian folk song with driving rhythm, "
             "strong percussion, dramatic male vocals, fierce energy",
    "fear": "A haunting, mysterious Ukrainian folk melody with minor key, "
            "eerie atmosphere, trembling vocals, dark undertones",
    "love": "A tender, romantic Ukrainian folk song with warm vocals, "
            "gentle accordion, sweet melodic lines, intimate feeling",
    "surprise": "An energetic, unexpected Ukrainian folk song with playful "
                "tempo changes, bright instrumentation, whimsical melody",
}


class AceStepModel(BaseMusicModel):
    """
    ACE-Step 1.5 music generation with optional LoRA.

    Requires the ACE-Step repository to be available.
    Set ACESTEP_PATH in config/settings.py to point to your installation.
    """

    MODEL_NAME = "ace_step_1.5"

    def __init__(
        self,
        device: str = "cuda",
        acestep_path: str | None = None,
        lora_path: str | None = None,
    ):
        super().__init__(device=device)
        self.acestep_path = acestep_path
        self.lora_path = lora_path
        self._dit_handler = None
        self._llm_handler = None

    def load_model(self) -> None:
        """
        Load the ACE-Step model.

        NOTE: This requires the ACE-Step repo to be cloned and its
        dependencies installed. See README.md for setup instructions.
        """
        logger.info("Loading ACE-Step 1.5 from %s", self.acestep_path)

        try:
            import sys
            if self.acestep_path:
                sys.path.insert(0, self.acestep_path)

            from acestep.handler import AceStepHandler
            from acestep.llm_inference import LLMHandler

            # Initialize handlers
            self._dit_handler = AceStepHandler()
            self._llm_handler = LLMHandler()

            # Initialize the service (downloads model from HF on first run)
            config_path = "acestep-v15-turbo"
            logger.info("Initializing ACE-Step service (config=%s, device=%s)...", config_path, self.device)

            status, success = self._dit_handler.initialize_service(
                project_root=self.acestep_path,
                config_path=config_path,
                device=self.device,
            )
            logger.info("ACE-Step init: %s (success=%s)", status, success)

            if not success:
                raise RuntimeError(f"ACE-Step initialization failed: {status}")

            # Load LoRA adapter if provided
            if self.lora_path:
                logger.info("Loading LoRA adapter from %s", self.lora_path)
                lora_msg = self._dit_handler.load_lora(self.lora_path)
                logger.info("LoRA load result: %s", lora_msg)

            self._is_loaded = True
            logger.info("ACE-Step loaded successfully (LoRA=%s)", bool(self.lora_path))

        except ImportError as e:
            logger.error(
                "ACE-Step not found. Clone it and set ACESTEP_PATH in config. "
                "See: https://github.com/ace-step/ACE-Step\n%s", e
            )
            raise

    def _build_prompt(self, base_prompt: str, params: MusicGenerationParams) -> str:
        """Build a full prompt incorporating emotion and music parameters."""
        parts = []

        # Add emotion-based prompt if available
        emotion_hint = EMOTION_PROMPT_MAP.get(params.emotion, "")
        if emotion_hint:
            parts.append(emotion_hint)

        # Add user's custom prompt
        if base_prompt:
            parts.append(base_prompt)

        # Add musical parameters
        param_parts = []
        if params.bpm:
            param_parts.append(f"{params.bpm} BPM")
        if params.key:
            param_parts.append(f"key of {params.key}")
        if param_parts:
            parts.append(", ".join(param_parts))

        return ". ".join(parts)

    def generate(
        self,
        prompt: str,
        lyrics: str | None = None,
        params: MusicGenerationParams | None = None,
        output_dir: Path | str = "outputs",
    ) -> MusicGenerationResult:
        """Generate music using ACE-Step 1.5."""
        self.ensure_loaded()

        if params is None:
            params = MusicGenerationParams()

        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        full_prompt = self._build_prompt(prompt, params)
        logger.info("Generating with prompt: %s", full_prompt[:100])

        t0 = time.time()

        # Build ACE-Step generation params
        from acestep.inference import GenerationParams, GenerationConfig, generate_music

        gen_params = GenerationParams(
            task_type="text2music",
            caption=full_prompt,
            lyrics=lyrics or "[Instrumental]",
            vocal_language=params.language or "unknown",
            bpm=params.bpm,
            keyscale=params.key or "",
            duration=float(params.duration_seconds) if params.duration_seconds else 30.0,
            inference_steps=params.num_inference_steps or 8,
            guidance_scale=params.guidance_scale or 7.0,
            seed=params.seed if params.seed else -1,
            thinking=False,  # disable LLM CoT for faster generation
        )

        gen_config = GenerationConfig(
            batch_size=1,
            audio_format="mp3",
        )

        result = generate_music(
            dit_handler=self._dit_handler,
            llm_handler=self._llm_handler,
            params=gen_params,
            config=gen_config,
            save_dir=str(output_dir),
        )

        elapsed = time.time() - t0

        # Find the generated audio file
        if result.audios and len(result.audios) > 0:
            audio_info = result.audios[0]
            # The audio dict typically has a 'path' key
            audio_path_str = audio_info.get("path", "")
            if audio_path_str:
                audio_path = Path(audio_path_str)
            else:
                # Fallback: look for most recent file in output_dir
                audio_files = sorted(output_dir.glob("*.mp3"), key=lambda f: f.stat().st_mtime, reverse=True)
                if not audio_files:
                    audio_files = sorted(output_dir.glob("*.flac"), key=lambda f: f.stat().st_mtime, reverse=True)
                if audio_files:
                    audio_path = audio_files[0]
                else:
                    raise RuntimeError("No audio file generated")
        else:
            raise RuntimeError(f"Generation failed: {result.error or result.status_message}")

        logger.info("Generated %s in %.1fs", audio_path.name, elapsed)

        return MusicGenerationResult(
            audio_path=audio_path,
            sample_rate=48000,
            duration_seconds=params.duration_seconds or 30,
            model_name=self.MODEL_NAME + ("_lora" if self.lora_path else "_base"),
            params_used=params,
            metadata={
                "prompt": full_prompt,
                "lyrics_provided": lyrics is not None,
                "generation_time_s": round(elapsed, 2),
                "lora": self.lora_path or "none",
            },
        )
