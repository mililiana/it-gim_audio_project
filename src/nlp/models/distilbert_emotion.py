"""
DistilBERT-based emotion detection model.

Uses bhadresh-savani/distilbert-base-uncased-emotion (fine-tuned).
Supports 6 emotions: sadness, joy, love, anger, fear, surprise.
"""

import logging

from transformers import pipeline

from .base import BaseEmotionModel, EmotionResult

logger = logging.getLogger(__name__)


class DistilBertEmotionModel(BaseEmotionModel):
    """Emotion detection using distilbert-base-uncased-emotion."""

    SUPPORTED_EMOTIONS = ["sadness", "joy", "love", "anger", "fear", "surprise"]

    # Default HuggingFace model — can be overridden with a local path
    DEFAULT_MODEL = "bhadresh-savani/distilbert-base-uncased-emotion"

    def __init__(self, model_name: str | None = None, device: str = "cpu"):
        super().__init__(
            model_name=model_name or self.DEFAULT_MODEL,
            device=device,
        )

    def load_model(self) -> None:
        """Load the HuggingFace text-classification pipeline."""
        logger.info("Loading emotion model: %s on %s", self.model_name, self.device)

        device_arg = 0 if self.device == "cuda" else -1
        self._pipeline = pipeline(
            "text-classification",
            model=self.model_name,
            top_k=None,
            device=device_arg,
            truncation=True,
            max_length=512,
        )
        self._is_loaded = True
        logger.info("Emotion model loaded successfully")

    def predict(self, text: str) -> EmotionResult:
        """Predict emotion for a single text input."""
        self.ensure_loaded()

        results = self._pipeline(text[:2000])
        scores = {r["label"]: r["score"] for r in results[0]}
        best = max(results[0], key=lambda x: x["score"])

        return EmotionResult(
            label=best["label"],
            confidence=best["score"],
            all_scores=scores,
        )

    def predict_batch(self, texts: list[str]) -> list[EmotionResult]:
        """Predict emotions for a batch of texts."""
        self.ensure_loaded()

        truncated = [t[:2000] for t in texts]
        batch_results = self._pipeline(truncated, batch_size=32)

        output = []
        for results in batch_results:
            scores = {r["label"]: r["score"] for r in results}
            best = max(results, key=lambda x: x["score"])
            output.append(
                EmotionResult(
                    label=best["label"],
                    confidence=best["score"],
                    all_scores=scores,
                )
            )
        return output
