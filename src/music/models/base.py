"""Abstract base class for music generation models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class MusicGenerationParams:
    """Parameters that control music generation."""

    # Emotion parameters (from NLP module)
    emotion: str = "joy"
    emotion_confidence: float = 1.0

    # Music parameters (user-adjustable)
    bpm: int | None = None
    key: str | None = None
    time_signature: str = "4"
    duration_seconds: int = 30
    language: str = "uk"

    # Generation control
    seed: int | None = None
    guidance_scale: float = 3.5
    num_inference_steps: int = 100


@dataclass
class MusicGenerationResult:
    """Result of music generation."""

    audio_path: Path
    sample_rate: int
    duration_seconds: float
    model_name: str
    params_used: MusicGenerationParams
    metadata: dict = field(default_factory=dict)


class BaseMusicModel(ABC):
    """
    Abstract base for all music generation models.

    To add a new model (e.g., MusicGen, Stable Audio), subclass this
    and implement: load_model(), generate().

    Example for teammates:
        class MusicGenModel(BaseMusicModel):
            MODEL_NAME = "musicgen"

            def load_model(self):
                # load your model here
                ...

            def generate(self, prompt, lyrics, params):
                # generate music
                ...

        # Then register it in src/music/generator.py MODEL_REGISTRY
    """

    MODEL_NAME: str = "base"

    def __init__(self, device: str = "cpu", **kwargs):
        self.device = device
        self._is_loaded = False

    @abstractmethod
    def load_model(self) -> None:
        """Load model weights into memory."""
        ...

    @abstractmethod
    def generate(
        self,
        prompt: str,
        lyrics: str | None,
        params: MusicGenerationParams,
        output_dir: Path | str = "outputs",
    ) -> MusicGenerationResult:
        """
        Generate music based on a text prompt and optional lyrics.

        Args:
            prompt: Text description of desired music style/mood.
            lyrics: Optional lyrics text (with [Verse]/[Chorus] tags).
            params: Generation parameters (emotion, bpm, duration, etc.).
            output_dir: Where to save the generated audio file.

        Returns:
            MusicGenerationResult with path to generated audio.
        """
        ...

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    def ensure_loaded(self) -> None:
        if not self._is_loaded:
            self.load_model()
            self._is_loaded = True
