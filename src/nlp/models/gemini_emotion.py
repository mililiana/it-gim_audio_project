"""
Gemini-based emotion detection model.

Uses Google Gemini API for multilingual emotion detection.
Primary use case: Ukrainian lyrics where local English-only models fail.
Supports any language Gemini understands (50+).
"""

import json
import logging
import os

from .base import BaseEmotionModel, EmotionResult

logger = logging.getLogger(__name__)

# The structured prompt that forces Gemini to return consistent emotion labels
EMOTION_PROMPT = """You are an emotion classifier for song lyrics and text.
Analyze the emotional tone of the following text and classify it into exactly ONE primary emotion.

Allowed emotions: joy, sadness, anger, fear, love, surprise

Return ONLY a valid JSON object with this exact structure (no markdown, no extra text):
{{"emotion": "<one of the allowed emotions>", "confidence": <float 0-1>, "all_scores": {{"joy": <float>, "sadness": <float>, "anger": <float>, "fear": <float>, "love": <float>, "surprise": <float>}}}}

The scores in all_scores must sum to approximately 1.0.

Text to analyze:
\"\"\"
{text}
\"\"\"
"""


class GeminiEmotionModel(BaseEmotionModel):
    """
    Emotion detection using Google Gemini API.

    Works with any language — ideal for Ukrainian lyrics.
    Requires GEMINI_API_KEY environment variable.
    """

    SUPPORTED_EMOTIONS = ["sadness", "joy", "love", "anger", "fear", "surprise"]
    DEFAULT_MODEL = "gemini-2.0-flash-lite"

    def __init__(self, model_name: str | None = None, device: str = "cpu"):
        super().__init__(
            model_name=model_name or self.DEFAULT_MODEL,
            device=device,  # not used for API-based model, kept for interface compatibility
        )
        self._client = None

    def load_model(self) -> None:
        """Initialize the Gemini client."""
        # Ensure .env is loaded (config/settings.py populates os.environ)
        try:
            import config.settings  # noqa: F401 — triggers .env loading
        except ImportError:
            pass

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is required. "
                "Get one at https://aistudio.google.com/apikey"
            )

        try:
            from google import genai

            self._client = genai.Client(api_key=api_key)
            self._is_loaded = True
            logger.info("Gemini client initialized (model=%s)", self.model_name)
        except ImportError:
            raise ImportError(
                "google-genai package required. Install with: "
                "pip install google-genai"
            )

    def _parse_response(self, response_text: str) -> dict:
        """Parse Gemini's JSON response, handling common formatting issues."""
        text = response_text.strip()

        # Strip markdown code fences if Gemini wraps the response
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()

        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            logger.warning("Failed to parse Gemini response: %s", text[:200])
            # Fallback: return neutral result
            return {
                "emotion": "joy",
                "confidence": 0.5,
                "all_scores": {e: 1 / 6 for e in self.SUPPORTED_EMOTIONS},
            }

        # Validate and normalize
        emotion = data.get("emotion", "joy").lower()
        if emotion not in self.SUPPORTED_EMOTIONS:
            emotion = "joy"

        all_scores = data.get("all_scores", {})
        # Ensure all emotions are present
        for e in self.SUPPORTED_EMOTIONS:
            if e not in all_scores:
                all_scores[e] = 0.0

        return {
            "emotion": emotion,
            "confidence": float(data.get("confidence", 0.5)),
            "all_scores": {k: float(v) for k, v in all_scores.items()},
        }

    def predict(self, text: str) -> EmotionResult:
        """Predict emotion for a single text using Gemini."""
        self.ensure_loaded()

        prompt = EMOTION_PROMPT.format(text=text[:3000])

        response = self._client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )

        parsed = self._parse_response(response.text)

        return EmotionResult(
            label=parsed["emotion"],
            confidence=parsed["confidence"],
            all_scores=parsed["all_scores"],
        )

    def predict_batch(self, texts: list[str]) -> list[EmotionResult]:
        """Predict emotions for multiple texts (sequential API calls)."""
        self.ensure_loaded()
        return [self.predict(t) for t in texts]
