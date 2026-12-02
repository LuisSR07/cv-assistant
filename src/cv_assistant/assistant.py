"""The use case: answer a visitor's question about Luis.

This module holds the rules of the conversation (validation, history limits) and knows
nothing about HTTP or about which AI provider is used. Both are plugged in from outside.
"""

from dataclasses import dataclass
from typing import Literal, Protocol, Sequence

from cv_assistant.knowledge import KnowledgeBase
from cv_assistant.prompts import build_system_prompt

MAX_QUESTION_LENGTH = 500
MAX_HISTORY_MESSAGES = 10


@dataclass(frozen=True)
class Message:
    role: Literal["user", "assistant"]
    content: str


class LanguageModel(Protocol):
    def reply(self, system: str, messages: list[Message]) -> str:
        """Return the model's answer to the conversation."""
        ...


class InvalidQuestionError(ValueError):
    """The visitor's question breaks a rule (empty, too long...)."""


class AssistantUnavailableError(Exception):
    """The language model could not produce an answer (network, outage, empty reply...)."""


class CVAssistant:
    def __init__(self, knowledge: KnowledgeBase, model: LanguageModel) -> None:
        # Built once at start-up: the knowledge does not change while the app runs.
        self._system_prompt = build_system_prompt(knowledge.load())
        self._model = model

    def answer(self, question: str, history: Sequence[Message] = ()) -> str:
        question = question.strip()
        self._validate(question)
        messages = [*self._recent(history), Message("user", question)]
        return self._model.reply(self._system_prompt, messages)

    @staticmethod
    def _validate(question: str) -> None:
        if not question:
            raise InvalidQuestionError("The question is empty.")
        if len(question) > MAX_QUESTION_LENGTH:
            raise InvalidQuestionError(
                f"The question is too long (maximum {MAX_QUESTION_LENGTH} characters)."
            )

    @staticmethod
    def _recent(history: Sequence[Message]) -> list[Message]:
        """Keep the last messages only, so cost per request stays bounded."""
        recent = list(history[-MAX_HISTORY_MESSAGES:])
        # The conversation sent to the model must start with a user message.
        while recent and recent[0].role != "user":
            recent.pop(0)
        return recent
