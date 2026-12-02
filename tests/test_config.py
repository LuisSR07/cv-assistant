from cv_assistant.config import Settings


def test_given_no_environment_variables_when_settings_are_loaded_then_safe_defaults_are_used():
    # Given
    environment: dict[str, str] = {}

    # When
    settings = Settings.from_env(environment)

    # Then
    assert settings.claude_model == "claude-opus-5-5"
    assert settings.allowed_origins == ["https://luissr07.github.io"]
    assert settings.max_requests_per_hour == 10


def test_given_environment_variables_when_settings_are_loaded_then_they_override_the_defaults():
    # Given
    environment = {
        "CLAUDE_MODEL": "claude-haiku-5-5",
        "ALLOWED_ORIGINS": "https://luissr07.github.io, http://localhost:8000",
        "MAX_REQUESTS_PER_HOUR": "25",
    }

    # When
    settings = Settings.from_env(environment)

    # Then
    assert settings.claude_model == "claude-haiku-5-5"
    assert settings.allowed_origins == ["https://luissr07.github.io", "http://localhost:8000"]
    assert settings.max_requests_per_hour == 25
