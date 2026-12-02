"""Test doubles shared by several test files."""

from cv_assistant.assistant import AssistantUnavailableError, Message


class FakeKnowledgeBase:
    def load(self) -> str:
        return "Luis lives in Vienna."


class FakeLanguageModel:
    """Stands in for Claude: returns a canned reply and remembers what it received."""

    def __init__(self, reply: str = "Luis is based in Vienna.") -> None:
        self._reply = reply
        self.calls: list[tuple[str, list[Message]]] = []

    def reply(self, system: str, messages: list[Message]) -> str:
        self.calls.append((system, messages))
        return self._reply


class UnavailableLanguageModel:
    """Stands in for Claude when the API is down."""

    def reply(self, system: str, messages: list[Message]) -> str:
        raise AssistantUnavailableError("The AI service is not available right now.")


class FakeClock:
    """A clock the test controls, so time-based rules can be tested without waiting."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds
