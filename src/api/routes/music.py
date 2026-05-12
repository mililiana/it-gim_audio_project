"""Music generation API routes with language-aware model routing."""

import logging

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from ..schemas import MusicGenerateRequest, MusicGenerateResponse
from ...music.generator import MusicGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/music", tags=["Music Generation"])

# Cache generators by language to avoid reloading
_generators: dict[str, MusicGenerator] = {}


def get_generator(language: str = "uk", device: str | None = None) -> MusicGenerator:
    """Get or create a generator using language-based routing (picks ACESTEP_PATH, LORA_PATH)."""
    if language not in _generators:
        from config.settings import DEFAULT_DEVICE
        _generators[language] = MusicGenerator.for_language(
            language, device=device or DEFAULT_DEVICE,
        )
    return _generators[language]


@router.post("/generate", response_model=MusicGenerateResponse)
async def generate_music(req: MusicGenerateRequest):
    """Generate music from a text prompt with emotion parameters."""
    try:
        gen = get_generator(language=req.language)

        extra_params = {}
        if req.bpm:
            extra_params["bpm"] = req.bpm
        if req.key:
            extra_params["key"] = req.key

        result = gen.generate(
            prompt=req.prompt,
            lyrics=req.lyrics,
            emotion=req.emotion,
            emotion_confidence=req.emotion_confidence,
            duration_seconds=req.duration_seconds,
            language=req.language,
            seed=req.seed,
            **extra_params,
        )

        return MusicGenerateResponse(
            audio_url=str(result.audio_path),
            duration_seconds=result.duration_seconds,
            model_used=result.model_name,
            emotion=req.emotion,
            metadata=result.metadata,
        )
    except ValueError as e:
        logger.error("Music generation ValueError: %s", e)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Music generation failed: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Music generation failed: {e}")


@router.get("/download/{filename}")
async def download_audio(filename: str):
    """Download a generated audio file."""
    from pathlib import Path

    audio_path = Path("outputs") / filename
    if not audio_path.exists():
        raise HTTPException(status_code=404, detail="Audio file not found")
    return FileResponse(audio_path, media_type="audio/mpeg", filename=filename)


@router.get("/models")
async def list_music_models():
    """List available music generation models."""
    return {"models": MusicGenerator.available_models()}
