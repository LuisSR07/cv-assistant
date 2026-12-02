from types import SimpleNamespace
from unittest.mock import MagicMock

import anthropic
import httpx2
import pytest

from cv_assistant.assistant import AssistantUnavailableError, Message
from cv_assistant.claude_model import REFUSAL_REPLY, ClaudeModel

CONVERSATION = [Message("user", "Where does Luis live?")]


def fake_response(*blocks: SimpleNamespace, stop_reason: str = "end_turn") -> SimpleNamespace:
    """Builds an object shaped like the SDK's response, with only the fields we read."""
    return SimpleNamespace(content=list(blocks), stop_reason=stop_reason)


def text_block(text: str) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=text)


def thinking_block() -> SimpleNamespace:
    return SimpleNamespace(type="thinking", thinking="")


@pytest.fixture
def client() -> MagicMock:
    client = MagicMock()
    client.beta.messages.create.return_value = fake_response(
        thinking_block(), text_block("Luis is based in Vienna.")
    )
    return client


def test_given_a_reply_with_thinking_and_text_when_asked_then_only_the_text_is_returned(client):
    # Given
    model = ClaudeModel(client, model="claude-opus-5-5")

    # When
    answer = model.reply("system prompt", CONVERSATION)

    # Then
    assert answer == "Luis is based in Vienna."


def test_given_a_conversation_when_asked_then_the_request_uses_the_configured_model_and_settings(client):
    # Given
    model = ClaudeModel(client, model="claude-opus-5-5")

    # When
    model.reply("system prompt", CONVERSATION)

    # Then
    request = client.beta.messages.create.call_args.kwargs
    assert request["model"] == "claude-opus-5-5"
    assert request["messages"] == [{"role": "user", "content": "Where does Luis live?"}]
    assert request["system"] == [
        {"type": "text", "text": "system prompt", "cache_control": {"type": "ephemeral"}}
    ]
    assert request["output_config"] == {"effort": "low"}
    assert request["fallbacks"] == "default"


def test_given_the_api_is_unreachable_when_asked_then_an_assistant_unavailable_error_is_raised(client):
    # Given
    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    client.beta.messages.create.side_effect = anthropic.APIConnectionError(request=request)
    model = ClaudeModel(client, model="claude-opus-5-5")

    # When / Then
    with pytest.raises(AssistantUnavailableError):
        model.reply("system prompt", CONVERSATION)


def test_given_the_model_declines_to_answer_when_asked_then_a_polite_fixed_reply_is_returned(client):
    # Given
    client.beta.messages.create.return_value = fake_response(stop_reason="refusal")
    model = ClaudeModel(client, model="claude-opus-5-5")

    # When
    answer = model.reply("system prompt", CONVERSATION)

    # Then
    assert answer == REFUSAL_REPLY


def test_given_a_reply_without_text_when_asked_then_an_assistant_unavailable_error_is_raised(client):
    # Given
    client.beta.messages.create.return_value = fake_response(thinking_block())
    model = ClaudeModel(client, model="claude-opus-5-5")

    # When / Then
    with pytest.raises(AssistantUnavailableError):
        model.reply("system prompt", CONVERSATION)
