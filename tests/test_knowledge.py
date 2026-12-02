from pathlib import Path

import pytest

from cv_assistant.knowledge import KnowledgeBaseError, MarkdownKnowledgeBase

REAL_KNOWLEDGE_FOLDER = Path(__file__).parent.parent / "knowledge"


def test_given_a_folder_with_markdown_files_when_loaded_then_each_file_is_included_with_its_name(tmp_path):
    # Given
    (tmp_path / "skills.md").write_text("Python and Docker", encoding="utf-8")
    (tmp_path / "profile.md").write_text("Based in Vienna", encoding="utf-8")
    knowledge = MarkdownKnowledgeBase(tmp_path)

    # When
    text = knowledge.load()

    # Then
    assert '<document source="profile.md">\nBased in Vienna\n</document>' in text
    assert '<document source="skills.md">\nPython and Docker\n</document>' in text


def test_given_files_created_in_any_order_when_loaded_then_they_are_sorted_by_name(tmp_path):
    # Given: created in reverse alphabetical order on purpose
    (tmp_path / "b.md").write_text("second", encoding="utf-8")
    (tmp_path / "a.md").write_text("first", encoding="utf-8")
    knowledge = MarkdownKnowledgeBase(tmp_path)

    # When
    text = knowledge.load()

    # Then
    assert text.index("first") < text.index("second")


def test_given_a_file_that_is_not_markdown_when_loaded_then_it_is_ignored(tmp_path):
    # Given
    (tmp_path / "profile.md").write_text("Based in Vienna", encoding="utf-8")
    (tmp_path / "notes.txt").write_text("private draft", encoding="utf-8")
    knowledge = MarkdownKnowledgeBase(tmp_path)

    # When
    text = knowledge.load()

    # Then
    assert "private draft" not in text


def test_given_an_empty_folder_when_loaded_then_an_error_is_raised(tmp_path):
    # Given
    knowledge = MarkdownKnowledgeBase(tmp_path)

    # When / Then
    with pytest.raises(KnowledgeBaseError, match="No markdown files"):
        knowledge.load()


def test_given_the_real_knowledge_folder_when_loaded_then_it_describes_luis():
    # Given
    knowledge = MarkdownKnowledgeBase(REAL_KNOWLEDGE_FOLDER)

    # When
    text = knowledge.load()

    # Then
    assert "Luis Alberto Sautto Rivera" in text
    assert 'source="experience.md"' in text
