"""Where the assistant's facts come from.

The rest of the app depends on the KnowledgeBase protocol, not on Markdown files.
A different source (a database, a search index for RAG) can be added later as a new
class with a load() method, without changing the code that uses it.
"""

from pathlib import Path
from typing import Protocol


class KnowledgeBaseError(Exception):
    """Raised when the knowledge base cannot be loaded."""


class KnowledgeBase(Protocol):
    def load(self) -> str:
        """Return every fact the assistant is allowed to use, as one text."""
        ...


class MarkdownKnowledgeBase:
    """Reads every .md file in a folder and wraps each one in a <document> tag."""

    def __init__(self, folder: Path) -> None:
        self._folder = folder

    def load(self) -> str:
        # sorted() makes the output identical on every run, which keeps the prompt
        # stable (and therefore cacheable by the API).
        files = sorted(self._folder.glob("*.md"))
        if not files:
            raise KnowledgeBaseError(f"No markdown files found in {self._folder}")

        documents = [
            f'<document source="{file.name}">\n{file.read_text(encoding="utf-8").strip()}\n</document>'
            for file in files
        ]
        return "\n\n".join(documents)
