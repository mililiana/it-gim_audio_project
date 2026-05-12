"""Abstract base class for emotion detection models."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class EmotionResult:
    """Result of emotion detection on a text input."""

    label: str
    confidence: float
    all_scores: dict[str, float]


class BaseEmotionModel(ABC):
    """
    Abstract base for all emotion detection models.

    To add a new model, subclass this and implement:
      - load_model()
      - predict(text) -> EmotionResult
      - predict_batch(texts) -> list[EmotionResult]
    """

    SUPPORTED_EMOTIONS: list[str] = []

    def __init__(self, model_name: str, device: str = "cpu"):
        self.model_name = model_name
        self.device = device
        self._model = None
        self._is_loaded = False

    @abstractmethod
    def load_model(self) -> None:
        """Load model weights into memory."""
        ...

    @abstractmethod
    def predict(self, text: str) -> EmotionResult:
        """Predict emotion for a single text."""
        ...

    @abstractmethod
    def predict_batch(self, texts: list[str]) -> list[EmotionResult]:
        """Predict emotions for a batch of texts."""
        ...

    @property
    def is_loaded(self) -> bool:
        return self._is_loaded

    def ensure_loaded(self) -> None:
        if not self._is_loaded:
            self.load_model()
            self._is_loaded = True
