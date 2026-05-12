"""Pydantic models for API request/response validation."""

from pydantic import BaseModel, Field


# ── Emotion Detection ──────────────────────────────────────


class EmotionRequest(BaseModel):
    text: str = Field(..., min_length=1, description="Text to analyze for emotion")
    language: str = Field("en", description="Language code — determines which model to use (en→distilbert, uk→gemini)")
    model: str | None = Field(None, description="Override: force a specific model (ignores language routing)")


class EmotionScore(BaseModel):
    label: str
    score: float


class EmotionResponse(BaseModel):
    emotion: str = Field(..., description="Detected primary emotion")
    confidence: float = Field(..., description="Confidence score 0-1")
    all_scores: dict[str, float] = Field(..., description="Scores for all emotions")
    model_used: str


class EmotionBatchRequest(BaseModel):
    texts: list[str] = Field(..., min_length=1, max_length=50)
    language: str = Field("en", description="Language code for auto model selection")
    model: str | None = Field(None, description="Override: force a specific model")


class EmotionBatchResponse(BaseModel):
    results: list[EmotionResponse]
    count: int


# ── Music Generation ───────────────────────────────────────


class MusicGenerateRequest(BaseModel):
    prompt: str = Field(..., description="Style/mood description for the music")
    lyrics: str | None = Field(None, description="Lyrics with [Verse]/[Chorus] tags")
    emotion: str = Field("joy", description="Target emotion for the music")
    emotion_confidence: float = Field(1.0, ge=0, le=1)
    model: str = Field("ace_step", description="Music generation model to use")

    # Optional music parameters
    bpm: int | None = Field(None, ge=40, le=240, description="Beats per minute")
    key: str | None = Field(None, description="Musical key, e.g. 'D major'")
    duration_seconds: int = Field(30, ge=5, le=240, description="Duration in seconds")
    language: str = Field("uk", description="Language code (ISO)")
    seed: int | None = Field(None, description="Random seed for reproducibility")


class MusicGenerateResponse(BaseModel):
    audio_url: str = Field(..., description="Path/URL to generated audio")
    duration_seconds: float
    model_used: str
    emotion: str
    metadata: dict


# ── Full Pipeline ──────────────────────────────────────────


class PipelineRequest(BaseModel):
    """Full pipeline: text → emotion → music."""

    text: str = Field(..., description="Text (lyrics) to detect emotion from")
    lyrics: str | None = Field(
        None,
        description="Formatted lyrics for generation. If None, uses 'text' field.",
    )
    prompt: str = Field(
        "",
        description="Additional style description for music generation",
    )
    emotion_model: str | None = Field(None, description="Override emotion model (auto-selects by language if None)")
    music_model: str | None = Field(None, description="Override music model (auto-selects by language if None)")
    duration_seconds: int = Field(30, ge=5, le=240)
    bpm: int | None = None
    key: str | None = None
    language: str = "uk"


class PipelineResponse(BaseModel):
    emotion: EmotionResponse
    music: MusicGenerateResponse


# ── Health & Info ──────────────────────────────────────────


class HealthResponse(BaseModel):
    status: str = "ok"
    version: str
    available_emotion_models: list[str]
    available_music_models: list[str]
