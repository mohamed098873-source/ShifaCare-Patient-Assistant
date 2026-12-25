from functools import lru_cache
from pathlib import Path

from pydantic import Field, FilePath, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.enums import LogFormat, LogLevel

# The project folder (the one that holds .env)
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Every setting the app needs, read from .env and checked when the app starts."""

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        extra="ignore",
        validate_default=True,
    )

    APP_NAME: str = "ShifaCare Patient Assistant"
    LOG_LEVEL: LogLevel = LogLevel.INFO
    LOG_FORMAT: LogFormat = LogFormat.CONSOLE

    # The LLM
    LLM_BASE_URL: str
    LLM_API_KEY: SecretStr
    LLM_MODEL: str
    LLM_TIMEOUT_SECONDS: float = Field(default=30, gt=0)
    
    # Database
    DATABASE_URL: SecretStr

    # The clinic's information
    CLINIC_INFO_PATH: Path = BASE_DIR / "data" / "clinic_info.md"

    # Prompt tokens warning
    PROMPT_TOKENS_WARNING: int = Field(default=3000, gt=0)


@lru_cache
def get_settings() -> Settings:
    """Read the settings once; everyone shares the same object."""
    return Settings()