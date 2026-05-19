from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_DIR = BACKEND_DIR.parent
load_dotenv(BACKEND_DIR / ".env")


def _parse_origins(value: str | None) -> list[str]:
    if not value:
        return [
            "http://127.0.0.1:5500",
            "http://localhost:5500",
            "http://127.0.0.1:3000",
            "http://localhost:3000",
        ]
    return [origin.strip() for origin in value.split(",") if origin.strip()]


@dataclass(frozen=True)
class Settings:
    app_name: str = "Chatbot RAG - Colombia Comparte"
    app_version: str = "1.0.0"
    model_name: str = os.getenv("MODEL_NAME", "paraphrase-multilingual-MiniLM-L12-v2")
    top_k: int = int(os.getenv("TOP_K", "3"))
    min_similarity: float = float(os.getenv("MIN_SIMILARITY", "0.28"))
    allowed_origins: list[str] = None  # type: ignore[assignment]
    data_path: Path = BACKEND_DIR / "data" / "chunks_colombia_comparte.csv"
    storage_dir: Path = BACKEND_DIR / "storage"

    def __post_init__(self) -> None:
        object.__setattr__(self, "allowed_origins", _parse_origins(os.getenv("ALLOWED_ORIGINS")))


settings = Settings()
