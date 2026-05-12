"""
High-level music generation service.

Supports language-aware model configuration:
  - Ukrainian → ACE-Step 1.5 + LoRA (fine-tuned on Ukrainian folk)
  - English   → ACE-Step 1.5 baseline (general model)

Designed so teammates can register new models easily.
"""

import logging
from pathlib import Path

from .models.base import BaseMusicModel, MusicGenerationParams, MusicGenerationResult
from .models.ace_step import AceStepModel

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────
# MODEL REGISTRY
#
# Teammates: to add your model, import it and add an entry:
#
#   from .models.your_model import YourModel
#   MODEL_REGISTRY["your_model"] = YourModel
#
# Then it's automatically available via the API at
#   POST /api/music/generate  {"model": "your_model", ...}
# ──────────────────────────────────────────────────────────

MODEL_REGISTRY: dict[str, type[BaseMusicModel]] = {
    "ace_step": AceStepModel,
    # "musicgen": MusicGenModel,       # TODO: teammate adds this
    # "stable_audio": StableAudioModel, # TODO: teammate adds this
}

# Language → model configuration
# Defines which model variant + kwargs to use per language
LANGUAGE_MUSIC_CONFIG: dict[str, dict] = {
    "uk": {
        "model_key": "ace_step",
        "use_lora": True,
        "description": "ACE-Step 1.5 + LoRA (Ukrainian folk fine-tuned)",
    },
    "en": {
        "model_key": "ace_step",
        "use_lora": False,
        "description": "ACE-Step 1.5 baseline (general)",
    },
}


class MusicGenerator:
    """
    Facade for music generation with language-aware model routing.

    Usage:
        # Auto-configure based on language
        gen = MusicGenerator.for_language("uk", device="cuda")
        result = gen.generate(
            prompt="Ukrainian wedding song",
            lyrics="[Verse 1]\\nГей, на весіллі...",
            emotion="joy",
        )

        # Or manual setup
        gen = MusicGenerator(model_key="ace_step", device="cuda", lora_path="/path/to/lora")
    """

    def __init__(
        self,
        model_key: str = "ace_step",
        device: str = "cuda",
        **model_kwargs,
    ):
        if model_key not in MODEL_REGISTRY:
            available = ", ".join(MODEL_REGISTRY.keys())
            raise ValueError(
                f"Unknown model '{model_key}'. Available: {available}"
            )

        model_cls = MODEL_REGISTRY[model_key]
        self.model: BaseMusicModel = model_cls(device=device, **model_kwargs)
        self.model_key = model_key
        self.model_kwargs = model_kwargs
        logger.info("MusicGenerator initialized with model=%s", model_key)

    @classmethod
    def for_language(cls, language: str, device: str = "cuda") -> "MusicGenerator":
        """
        Create a MusicGenerator configured for a specific language.

        - "uk" → ACE-Step + LoRA (Ukrainian folk fine-tuned)
        - "en" → ACE-Step baseline
        - other → ACE-Step baseline (fallback)
        """
        from config.settings import LORA_PATH, ACESTEP_PATH

        config = LANGUAGE_MUSIC_CONFIG.get(language, LANGUAGE_MUSIC_CONFIG.get("en", {}))
        model_key = config.get("model_key", "ace_step")
        use_lora = config.get("use_lora", False)

        kwargs = {}
        if ACESTEP_PATH:
            kwargs["acestep_path"] = ACESTEP_PATH
        if use_lora and LORA_PATH:
            kwargs["lora_path"] = LORA_PATH

        logger.info(
            "Language '%s' → model=%s, lora=%s (%s)",
            language, model_key, use_lora, config.get("description", ""),
        )

        return cls(model_key=model_key, device=device, **kwargs)

    def generate(
        self,
        prompt: str,
        lyrics: str | None = None,
        emotion: str = "joy",
        emotion_confidence: float = 1.0,
        output_dir: str | Path = "outputs",
        **kwargs,
    ) -> MusicGenerationResult:
        """
        Generate music with emotion-aware parameters.

        Args:
            prompt: Style/mood description.
            lyrics: Optional lyrics with section tags.
            emotion: Detected or user-specified emotion.
            emotion_confidence: How confident the NLP model is.
            output_dir: Where to save the audio.
            **kwargs: Additional params (bpm, key, duration_seconds, etc.)
        """
        params = MusicGenerationParams(
            emotion=emotion,
            emotion_confidence=emotion_confidence,
            **kwargs,
        )

        return self.model.generate(
            prompt=prompt,
            lyrics=lyrics,
            params=params,
            output_dir=output_dir,
        )

    @staticmethod
    def available_models() -> list[str]:
        return list(MODEL_REGISTRY.keys())

    @staticmethod
    def language_config() -> dict[str, dict]:
        """Return which model configuration is used for each language."""
        return dict(LANGUAGE_MUSIC_CONFIG)
