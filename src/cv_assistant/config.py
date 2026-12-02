"""Settings read from environment variables (never hard-coded in the source)."""

from collections.abc import Mapping
from dataclasses import dataclass

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_ORIGINS = "https://luissr07.github.io"
DEFAULT_MAX_REQUESTS_PER_HOUR = 10


@dataclass(frozen=True)
class Settings:
    claude_model: str
    allowed_origins: list[str]
    max_requests_per_hour: int

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> "Settings":
        origins = environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS)
        return cls(
            claude_model=environ.get("CLAUDE_MODEL", DEFAULT_MODEL),
            allowed_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
            max_requests_per_hour=int(
                environ.get("MAX_REQUESTS_PER_HOUR", DEFAULT_MAX_REQUESTS_PER_HOUR)
            ),
        )
