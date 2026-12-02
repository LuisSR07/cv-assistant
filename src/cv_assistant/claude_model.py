"""Adapter that connects the assistant to the Anthropic Claude API.

It implements the LanguageModel protocol from assistant.py. Everything specific to
Anthropic (SDK calls, request format, error types) stays in this file.
"""

import logging

import anthropic

from cv_assistant.assistant import AssistantUnavailableError, Message

logger = logging.getLogger(__name__)

# Enables the server-side fallback: if the model declines a request for policy reasons,
# the API retries it on a suitable fallback model within the same call.
FALLBACK_BETA = "server-side-fallback-2026-07-01"

REFUSAL_REPLY = (
    "Sorry, I can't help with that. I can answer questions about Luis's experience, "
    "skills and projects."
)


class ClaudeModel:
    def __init__(self, client: anthropic.Anthropic, model: str, max_tokens: int = 2048) -> None:
        self._client = client
        self._model = model
        # Caps the length (and cost) of each reply. Includes the model's internal thinking.
        self._max_tokens = max_tokens

    def reply(self, system: str, messages: list[Message]) -> str:
        try:
            response = self._client.beta.messages.create(
                model=self._model,
                max_tokens=self._max_tokens,
                # The system prompt is identical on every request, so we mark it for caching.
                system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
                messages=[{"role": m.role, "content": m.content} for m in messages],
                # A chat about a CV does not need deep reasoning: low effort is faster and cheaper.
                output_config={"effort": "low"},
                betas=[FALLBACK_BETA],
                fallbacks="default",
            )
        except anthropic.APIError as error:
            # The SDK has already retried temporary failures (rate limits, 5xx); see main.py.
            logger.warning("Claude API call failed: %s", type(error).__name__)
            raise AssistantUnavailableError("The AI service is not available right now.") from error

        if response.stop_reason == "refusal":
            return REFUSAL_REPLY

        text = "".join(block.text for block in response.content if block.type == "text").strip()
        if not text:
            raise AssistantUnavailableError("The AI service returned an empty answer.")
        return text
