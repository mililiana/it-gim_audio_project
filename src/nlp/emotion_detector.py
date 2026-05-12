"""
High-level emotion detection service.

Supports language-aware model routing:
  - English  → DistilBERT (local, fine-tuned, fast)
  - Ukrainian → OpenAI GPT-4o-mini (API-based, multilingual)
  - Other    → OpenAI GPT-4o-mini (fallback for any language)
"""

import logging

from .models.base import BaseEmotionModel, EmotionResult
from .models.distilbert_emotion import DistilBertEmotionModel
from .models.gemini_emotion import GeminiEmotionModel
from .models.openai_emotion import OpenAIEmotionModel

logger = logging.getLogger(__name__)

# Registry of available emotion models
MODEL_REGISTRY: dict[str, type[BaseEmotionModel]] = {
    "distilbert": DistilBertEmotionModel,
    "gemini": GeminiEmotionModel,
    "openai": OpenAIEmotionModel,
}

# Language → preferred model mapping
LANGUAGE_MODEL_MAP: dict[str, str] = {
    "en": "distilbert",   # English: local fine-tuned model
    "uk": "openai",       # Ukrainian: OpenAI API (multilingual)
}
DEFAULT_MODEL_FOR_UNKNOWN_LANG = "openai"  # GPT handles 50+ languages


class EmotionDetector:
    """
    Facade for emotion detection with language-aware model routing.

    Usage:
        # Auto-select model based on language
        detector = EmotionDetector(language="uk")
        result = detector.detect("Василино, Василино, люба Василино!")
        # → uses Gemini

        detector = EmotionDetector(language="en")
        result = detector.detect("I feel so happy today!")
        # → uses DistilBERT

        # Or force a specific model
        detector = EmotionDetector(model_key="distilbert")
        result = detector.detect("Hello world")
    """

    def __init__(
        self,
        model_key: str | None = None,
        language: str | None = None,
        device: str = "cpu",
    ):
        # If model_key is explicitly provided, use it
        # Otherwise, pick based on language
        if model_key is None and language is not None:
            model_key = LANGUAGE_MODEL_MAP.get(language, DEFAULT_MODEL_FOR_UNKNOWN_LANG)
            logger.info("Language '%s' → auto-selected model '%s'", language, model_key)
        elif model_key is None:
            model_key = "distilbert"  # default fallback

        if model_key not in MODEL_REGISTRY:
            available = ", ".join(MODEL_REGISTRY.keys())
            raise ValueError(
                f"Unknown model '{model_key}'. Available: {available}"
            )

        model_cls = MODEL_REGISTRY[model_key]
        self.model: BaseEmotionModel = model_cls(device=device)
        self.model_key = model_key
        self.language = language
        logger.info("EmotionDetector initialized: model=%s, language=%s", model_key, language)

    def detect(self, text: str) -> EmotionResult:
        """Detect emotion in a single text."""
        return self.model.predict(text)

    def detect_batch(self, texts: list[str]) -> list[EmotionResult]:
        """Detect emotions in multiple texts."""
        return self.model.predict_batch(texts)

    @property
    def supported_emotions(self) -> list[str]:
        return self.model.SUPPORTED_EMOTIONS

    @staticmethod
    def available_models() -> list[str]:
        return list(MODEL_REGISTRY.keys())

    @staticmethod
    def language_model_mapping() -> dict[str, str]:
        """Return which model is used for each language."""
        return dict(LANGUAGE_MODEL_MAP)

    @staticmethod
    def model_for_language(language: str) -> str:
        """Get the recommended model for a given language code."""
        return LANGUAGE_MODEL_MAP.get(language, DEFAULT_MODEL_FOR_UNKNOWN_LANG)
