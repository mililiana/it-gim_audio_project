"""
MoodMelody API — Emotion-Aware Music Generation

FastAPI application that serves two core modules:
  1. NLP Emotion Detection (from lyrics/text)
  2. Music Generation (conditioned on detected emotion)
"""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from .schemas import HealthResponse
from .routes import emotion, music, pipeline
from ..nlp.emotion_detector import EmotionDetector
from ..music.generator import MusicGenerator

# ── Logging ────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
)

# ── App ────────────────────────────────────────────────────
app = FastAPI(
    title="MoodMelody API",
    description=(
        "Emotion-aware music generation for content creators. "
        "Detects mood from text/lyrics using NLP, then generates "
        "original music matching that emotional tone."
    ),
    version="0.1.0",
)

# ── CORS (for frontend / teammates) ───────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ─────────────────────────────────────────────────
app.include_router(emotion.router, prefix="/api")
app.include_router(music.router, prefix="/api")
app.include_router(pipeline.router, prefix="/api")

# ── Static files for generated audio ──────────────────────
outputs_dir = Path("outputs")
outputs_dir.mkdir(exist_ok=True)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")


# ── Health Check ───────────────────────────────────────────
@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        version="0.1.0",
        available_emotion_models=EmotionDetector.available_models(),
        available_music_models=MusicGenerator.available_models(),
    )


@app.get("/")
async def root():
    return {
        "name": "MoodMelody API",
        "docs": "/docs",
        "health": "/health",
    }
