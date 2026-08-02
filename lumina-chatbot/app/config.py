"""
Centralized application configuration.

All settings are sourced from environment variables (with sane defaults),
loaded via python-dotenv so a local `.env` file works out of the box.
Keeping every tunable in one place makes the app easy to configure
across dev / staging / production without touching code.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ("1", "true", "yes", "on")


class Settings:
    # --- App metadata -----------------------------------------------------
    APP_NAME: str = os.getenv("APP_NAME", "Lumina Hybrid Chatbot")
    APP_VERSION: str = "1.0.0"
    ENV: str = os.getenv("ENV", "development")  # development | staging | production
    DEBUG: bool = _bool("DEBUG", ENV == "development")

    # --- Server -------------------------------------------------------------
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    CORS_ORIGINS: list[str] = os.getenv("CORS_ORIGINS", "*").split(",")

    # --- Database -----------------------------------------------------------
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'data' / 'lumina.db'}"
    )

    # --- Security -------------------------------------------------------------
    API_KEY: str | None = os.getenv("API_KEY")  # if set, required on write endpoints
    REQUIRE_API_KEY: bool = _bool("REQUIRE_API_KEY", False)

    # --- Rate limiting --------------------------------------------------------
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "60"))
    RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))

    # --- Hybrid engine tuning ---------------------------------------------
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.35"))
    MAX_HISTORY_MESSAGES: int = int(os.getenv("MAX_HISTORY_MESSAGES", "50"))

    # --- Paths ----------------------------------------------------------------
    DATA_DIR: Path = BASE_DIR / "data"
    KNOWLEDGE_BASE_SEED: Path = DATA_DIR / "knowledge_base.json"
    RULES_FILE: Path = DATA_DIR / "rules.json"
    LOG_DIR: Path = BASE_DIR / "logs"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


settings = Settings()
settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
