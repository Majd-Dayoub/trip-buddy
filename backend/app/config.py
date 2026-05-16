import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str | None
    google_places_api_key: str | None
    gemini_model: str


@lru_cache
def get_settings() -> Settings:
    _load_env_file()
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        google_places_api_key=os.getenv("GOOGLE_PLACES_API_KEY"),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    )


def _load_env_file() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'\"")

        if key and key not in os.environ:
            os.environ[key] = value
