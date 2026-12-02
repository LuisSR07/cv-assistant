"""Settings read from environment variables (never hard-coded in the source)."""

from collections.abc import Mapping
from dataclasses import dataclass, field

DEFAULT_MODEL = "claude-opus-5-5"
DEFAULT_ORIGINS = "https://luissr07.github.io"
DEFAULT_MAX_REQUESTS_PER_HOUR = 10


class ConfigurationError(Exception):
    """A required setting is missing or invalid. The app refuses to start."""


@dataclass(frozen=True)
class Settings:
    # repr=False keeps the key out of logs and error messages if Settings is ever printed.
    anthropic_api_key: str = field(repr=False)
    claude_model: str
    allowed_origins: list[str]
    max_requests_per_hour: int

    @classmethod
    def from_env(cls, environ: Mapping[str, str]) -> "Settings":
        # Fail fast: without a key every question would fail, so better not to start at all.
        api_key = environ.get("ANTHROPIC_API_KEY", "").strip()
        if not api_key:
            raise ConfigurationError("ANTHROPIC_API_KEY is not set.")

        origins = environ.get("ALLOWED_ORIGINS", DEFAULT_ORIGINS)
        return cls(
            anthropic_api_key=api_key,
            claude_model=environ.get("CLAUDE_MODEL", DEFAULT_MODEL),
            allowed_origins=[origin.strip() for origin in origins.split(",") if origin.strip()],
            max_requests_per_hour=int(
                environ.get("MAX_REQUESTS_PER_HOUR", DEFAULT_MAX_REQUESTS_PER_HOUR)
            ),
        )
