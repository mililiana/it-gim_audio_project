# MoodMelody — Emotion-Aware Music Generation

Automatic emotion detection from text/lyrics + AI music generation that matches the detected mood. Built for content creators who need original, mood-appropriate music for short-form video.

## Architecture

```
Text / Lyrics
      │
      ▼
┌─────────────────────┐
│  NLP Emotion Module  │  ← distilbert-base-uncased-emotion
│  (detects mood)      │    (fine-tuned, 6 emotions)
└────────┬────────────┘
         │ emotion + confidence
         ▼
┌─────────────────────┐
│  Music Generation    │  ← ACE-Step 1.5 + LoRA (Ukrainian folk)
│  Module              │    + extensible for other models
└────────┬────────────┘
         │
         ▼
    Generated Audio (.mp3)
```

**Two core modules:**

| Module | Purpose | Models |
|--------|---------|--------|
| `src/nlp/` | Detect emotion from lyrics/text | `distilbert-base-uncased-emotion` |
| `src/music/` | Generate music conditioned on emotion | ACE-Step 1.5, ACE-Step 1.5 + LoRA |

**API Backend:** FastAPI with endpoints for each module + a full pipeline endpoint.


## Quick Start

### 1. Clone & Setup

```bash
git clone <repo-url>
cd audio_project

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure

Edit `config/settings.py`:

```python
ACESTEP_PATH = "/path/to/your/ACE-Step-1.5"
LORA_PATH = "/path/to/final_lora/adapter"  # or None for base model
DEFAULT_DEVICE = "cuda"  # or "cpu"
```

### 3. Run the API

```bash
bash scripts/run_server.sh
# or directly:
uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload
```

API docs: http://localhost:8000/docs

### 4. Try it

```bash
# Detect emotion
curl -X POST http://localhost:8000/api/emotion/detect \
  -H "Content-Type: application/json" \
  -d '{"text": "Гуляю я, гей! Гуляю я."}'

# Full pipeline: text - emotion - music
curl -X POST http://localhost:8000/api/pipeline/generate \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Василино, Василино, люба Василино!",
    "duration_seconds": 30,
    "language": "uk"
  }'
```

## Adding a New Model (For Teammates)

The project is designed so you can plug in new models without touching existing code.

### Adding a new emotion model:

1. Create `src/nlp/models/your_model.py`
2. Subclass `BaseEmotionModel` and implement `load_model()`, `predict()`, `predict_batch()`
3. Register it in `src/nlp/emotion_detector.py`:
   ```python
   MODEL_REGISTRY["your_model"] = YourModel
   ```

### Adding a new music model:

1. Create `src/music/models/your_model.py`
2. Subclass `BaseMusicModel` and implement `load_model()`, `generate()`
3. Register it in `src/music/generator.py`:
   ```python
   MODEL_REGISTRY["your_model"] = YourModel
   ```

That's it — the model is now available via the API.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check + available models |
| `POST` | `/api/emotion/detect` | Detect emotion from text |
| `POST` | `/api/emotion/detect-batch` | Batch emotion detection |
| `GET` | `/api/emotion/models` | List emotion models |
| `POST` | `/api/music/generate` | Generate music |
| `GET` | `/api/music/models` | List music models |
| `POST` | `/api/pipeline/generate` | Full pipeline (text → emotion → music) |

## Evaluation Criteria (Course)

1. **Team Presentation and Pitch** (4 pts) — roles, contributions
2. **Technical Solutions and Modeling Decisions** (8 pts) — tools, justification, implementation
3. **Educational Outcomes** (4 pts) — new skills learned
4. **Relevance and Value** (4 pts) — problem significance, target audience

## Team

- **Liliana Mirchuk** — NLP emotion module, ACE-Step LoRA training, backend architecture

