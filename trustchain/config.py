"""Application configuration loaded from environment variables."""

from dataclasses import dataclass
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

VALID_MODES = {"live", "offline", "hybrid"}


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str
    ai_mode: str
    gemini_model: str
    gemini_timeout_seconds: int
    database_path: Path


def get_settings() -> Settings:
    """Read settings without requiring credentials; offline use is the default."""
    mode = os.getenv("AI_MODE", "hybrid").strip().lower()
    if mode not in VALID_MODES:
        mode = "hybrid"
    try:
        timeout = max(1, min(90, int(os.getenv("GEMINI_TIMEOUT_SECONDS", "20"))))
    except ValueError:
        timeout = 20
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", "").strip(),
        ai_mode=mode,
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip(),
        gemini_timeout_seconds=timeout,
        database_path=Path(os.getenv("DATABASE_PATH", "trustchain.db")),
    )

