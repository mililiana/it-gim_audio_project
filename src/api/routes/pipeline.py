"""
Full pipeline route: text → emotion detection → music generation.

Language-aware: automatically selects the right models based on language.
  - Ukrainian: OpenAI (ChatGPT) emotion + ACE-Step LoRA music
  - English:   DistilBERT emotion + ACE-Step baseline music
"""

from fastapi import APIRouter, HTTPException

from ..schemas import (
    PipelineRequest,
    PipelineResponse,
    EmotionResponse,
    MusicGenerateResponse,
)
from ...nlp.emotion_detector import EmotionDetector
from ...music.generator import MusicGenerator

router = APIRouter(prefix="/pipeline", tags=["Full Pipeline"])


@router.post("/generate", response_model=PipelineResponse)
async def run_pipeline(req: PipelineRequest):
    """
    Full pipeline: detect emotion from text, then generate music.

    Models are auto-selected based on the 'language' field:
      uk → Gemini (emotion) + ACE-Step LoRA (music)
      en → DistilBERT (emotion) + ACE-Step baseline (music)

    Set emotion_model/music_model to override.
    """
    try:
        # Step 1: Detect emotion (language-aware)
        detector = EmotionDetector(
            model_key=req.emotion_model,  # None = auto-select by language
            language=req.language,
        )
        emotion_result = detector.detect(req.text)

        emotion_response = EmotionResponse(
            emotion=emotion_result.label,
            confidence=emotion_result.confidence,
            all_scores=emotion_result.all_scores,
            model_used=detector.model_key,
        )

        # Step 2: Generate music (language-aware)
        if req.music_model:
            gen = MusicGenerator(model_key=req.music_model)
        else:
            gen = MusicGenerator.for_language(req.language)

        lyrics_for_gen = req.lyrics or req.text
        extra_params = {}
        if req.bpm:
            extra_params["bpm"] = req.bpm
        if req.key:
            extra_params["key"] = req.key

        music_result = gen.generate(
            prompt=req.prompt,
            lyrics=lyrics_for_gen,
            emotion=emotion_result.label,
            emotion_confidence=emotion_result.confidence,
            duration_seconds=req.duration_seconds,
            language=req.language,
            **extra_params,
        )

        music_response = MusicGenerateResponse(
            audio_url=str(music_result.audio_path),
            duration_seconds=music_result.duration_seconds,
            model_used=music_result.model_name,
            emotion=emotion_result.label,
            metadata=music_result.metadata,
        )

        return PipelineResponse(
            emotion=emotion_response,
            music=music_response,
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Pipeline failed: {e}")
