"""Audio processing utilities shared across modules."""

from pathlib import Path


def get_audio_duration(filepath: str | Path) -> float:
    """Get audio file duration in seconds."""
    import librosa

    y, sr = librosa.load(str(filepath), sr=None)
    return len(y) / sr


def convert_to_mp3(input_path: str | Path, output_path: str | Path) -> Path:
    """Convert any audio format to MP3."""
    from pydub import AudioSegment

    audio = AudioSegment.from_file(str(input_path))
    output_path = Path(output_path).with_suffix(".mp3")
    audio.export(str(output_path), format="mp3")
    return output_path


def load_lyrics(filepath: str | Path) -> str:
    """Load lyrics from a .lyrics.txt file."""
    return Path(filepath).read_text(encoding="utf-8")


def load_song_metadata(filepath: str | Path) -> dict:
    """Load song annotation JSON."""
    import json

    return json.loads(Path(filepath).read_text(encoding="utf-8"))
