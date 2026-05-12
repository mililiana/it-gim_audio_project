"""Emotion detection API routes with language-aware model routing."""

import logging

from fastapi import APIRouter, HTTPException

logger = logging.getLogger(__name__)

from ..schemas import (
    EmotionRequest,
    EmotionResponse,
    EmotionBatchRequest,
    EmotionBatchResponse,
)
from ...nlp.emotion_detector import EmotionDetector

router = APIRouter(prefix="/emotion", tags=["Emotion Detection"])

# Cache detectors by (model_key, language) to avoid reloading
_detectors: dict[str, EmotionDetector] = {}


def get_detector(model_key: str | None = None, language: str = "en") -> EmotionDetector:
    """Get or create a detector, using language-based routing if no model specified."""
    if model_key:
        cache_key = model_key
    else:
        model_key = EmotionDetector.model_for_language(language)
        cache_key = f"{language}:{model_key}"

    if cache_key not in _detectors:
        _detectors[cache_key] = EmotionDetector(model_key=model_key, language=language)
    return _detectors[cache_key]


@router.post("/detect", response_model=EmotionResponse)
async def detect_emotion(req: EmotionRequest):
    """
    Detect the primary emotion in a text.

    Model is auto-selected based on language:
    - en → distilbert (local, fast)
    - uk → gemini (multilingual, API-based)

    Set 'model' to override the automatic selection.
    """
    try:
        detector = get_detector(model_key=req.model, language=req.language)
        result = detector.detect(req.text)
        return EmotionResponse(
            emotion=result.label,
            confidence=result.confidence,
            all_scores=result.all_scores,
            model_used=detector.model_key,
        )
    except ValueError as e:
        logger.error("Emotion detection ValueError: %s", e)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Emotion detection failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Emotion detection failed: {e}")


@router.post("/detect-batch", response_model=EmotionBatchResponse)
async def detect_emotion_batch(req: EmotionBatchRequest):
    """Detect emotions in multiple texts at once."""
    try:
        detector = get_detector(model_key=req.model, language=req.language)
        results = detector.detect_batch(req.texts)
        return EmotionBatchResponse(
            results=[
                EmotionResponse(
                    emotion=r.label,
                    confidence=r.confidence,
                    all_scores=r.all_scores,
                    model_used=detector.model_key,
                )
                for r in results
            ],
            count=len(results),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/models")
async def list_emotion_models():
    """List available emotion detection models and language routing."""
    return {
        "models": EmotionDetector.available_models(),
        "language_routing": EmotionDetector.language_model_mapping(),
    }
