import pytest

from cv_assistant.config import ConfigurationError, Settings


def test_given_only_the_api_key_when_settings_are_loaded_then_safe_defaults_are_used():
    # Given
    environment = {"ANTHROPIC_API_KEY": "test-key"}

    # When
    settings = Settings.from_env(environment)

    # Then
    assert settings.anthropic_api_key == "test-key"
    assert settings.claude_model == "claude-opus-5-5"
    assert settings.allowed_origins == ["https://luissr07.github.io"]
    assert settings.max_requests_per_hour == 10


def test_given_environment_variables_when_settings_are_loaded_then_they_override_the_defaults():
    # Given
    environment = {
        "ANTHROPIC_API_KEY": "test-key",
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


@pytest.mark.parametrize("environment", [{}, {"ANTHROPIC_API_KEY": "   "}])
def test_given_no_api_key_when_settings_are_loaded_then_the_app_refuses_to_start(environment):
    # Given: a missing or blank key (the parameter above)

    # When / Then
    with pytest.raises(ConfigurationError, match="ANTHROPIC_API_KEY"):
        Settings.from_env(environment)


def test_given_loaded_settings_when_they_are_printed_then_the_api_key_is_not_shown():
    # Given
    settings = Settings.from_env({"ANTHROPIC_API_KEY": "sk-secret-value"})

    # When
    printed = repr(settings)

    # Then
    assert "sk-secret-value" not in printed
