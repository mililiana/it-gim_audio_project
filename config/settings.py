"""
Project-wide settings.

Reads from .env file automatically. Copy .env.example to .env and fill in your values.
Teammates: just update your .env — no need to edit this file.
"""

import os
from pathlib import Path

# Load .env file if it exists
PROJECT_ROOT = Path(__file__).resolve().parent.parent
_env_file = PROJECT_ROOT / ".env"
if _env_file.exists():
    for line in _env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            key, value = key.strip(), value.strip()
            if key and key not in os.environ:  # don't override existing env vars
                os.environ[key] = value

# ── Paths ──────────────────────────────────────────────────

DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

# ACE-Step installation path (clone from https://github.com/ace-step/ACE-Step)
ACESTEP_PATH: str | None = os.environ.get("ACESTEP_PATH")

# LoRA adapter path (from lab5 training)
LORA_PATH: str | None = os.environ.get("LORA_PATH")

# ── OpenAI API (for Ukrainian emotion detection) ─────────

OPENAI_API_KEY: str | None = os.environ.get("OPENAI_API_KEY")

# ── Gemini API (optional fallback) ───────────────────────

GEMINI_API_KEY: str | None = os.environ.get("GEMINI_API_KEY")

# ── Model Defaults ─────────────────────────────────────────

DEFAULT_EMOTION_MODEL = "distilbert"
DEFAULT_MUSIC_MODEL = "ace_step"
DEFAULT_DEVICE = os.environ.get("DEFAULT_DEVICE", "cuda")

# ── API Settings ───────────────────────────────────────────

API_HOST = os.environ.get("API_HOST", "0.0.0.0")
API_PORT = int(os.environ.get("API_PORT", "8000"))

# ── Music Generation Defaults ──────────────────────────────

DEFAULT_DURATION_SECONDS = 30
DEFAULT_LANGUAGE = "uk"
DEFAULT_GUIDANCE_SCALE = 3.5
DEFAULT_NUM_INFERENCE_STEPS = 100
