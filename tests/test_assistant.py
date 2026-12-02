import pytest
from fakes import FakeKnowledgeBase, FakeLanguageModel

from cv_assistant.assistant import (
    MAX_HISTORY_MESSAGES,
    MAX_QUESTION_LENGTH,
    CVAssistant,
    InvalidQuestionError,
    Message,
)


@pytest.fixture
def model() -> FakeLanguageModel:
    return FakeLanguageModel()


@pytest.fixture
def assistant(model: FakeLanguageModel) -> CVAssistant:
    return CVAssistant(FakeKnowledgeBase(), model)


def test_given_a_question_when_answered_then_the_model_reply_is_returned(assistant):
    # Given
    question = "Where does Luis live?"

    # When
    answer = assistant.answer(question)

    # Then
    assert answer == "Luis is based in Vienna."


def test_given_a_question_when_answered_then_the_model_receives_the_knowledge_inside_the_instructions(assistant, model):
    # Given
    question = "Where does Luis live?"

    # When
    assistant.answer(question)

    # Then
    system, _ = model.calls[0]
    assert "<knowledge>\nLuis lives in Vienna.\n</knowledge>" in system


def test_given_a_question_with_extra_spaces_when_answered_then_it_is_sent_trimmed(assistant, model):
    # Given
    question = "   Where does Luis live?  \n"

    # When
    assistant.answer(question)

    # Then
    _, messages = model.calls[0]
    assert messages == [Message("user", "Where does Luis live?")]


@pytest.mark.parametrize("question", ["", "   ", "\n\t"])
def test_given_an_empty_question_when_answered_then_it_is_rejected_without_calling_the_model(assistant, model, question):
    # Given: an empty or blank question

    # When / Then
    with pytest.raises(InvalidQuestionError, match="empty"):
        assistant.answer(question)
    assert model.calls == []


def test_given_a_question_that_is_too_long_when_answered_then_it_is_rejected_without_calling_the_model(assistant, model):
    # Given
    question = "a" * (MAX_QUESTION_LENGTH + 1)

    # When / Then
    with pytest.raises(InvalidQuestionError, match="too long"):
        assistant.answer(question)
    assert model.calls == []


def test_given_a_previous_conversation_when_a_new_question_is_answered_then_the_model_receives_it_in_order(assistant, model):
    # Given
    history = [
        Message("user", "Where does Luis live?"),
        Message("assistant", "Luis is based in Vienna."),
    ]

    # When
    assistant.answer("Does he speak German?", history)

    # Then
    _, messages = model.calls[0]
    assert messages == [*history, Message("user", "Does he speak German?")]


def test_given_a_long_conversation_when_a_new_question_is_answered_then_only_recent_messages_are_sent(assistant, model):
    # Given: more history than allowed, alternating user / assistant
    history = [
        Message("user" if i % 2 == 0 else "assistant", f"message {i}")
        for i in range(MAX_HISTORY_MESSAGES + 5)
    ]

    # When
    assistant.answer("Last question", history)

    # Then: the oldest messages are dropped and the conversation still starts with the user
    _, messages = model.calls[0]
    assert len(messages) <= MAX_HISTORY_MESSAGES + 1
    assert messages[0].role == "user"
    assert messages[-1] == Message("user", "Last question")
    assert messages[-2] == history[-1]
