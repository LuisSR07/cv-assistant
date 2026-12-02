"""Entry point for Vercel, which looks for a variable called `app` in this file.

It only connects things: the real code lives in src/cv_assistant/main.py.
"""

import sys
from pathlib import Path

# Our package lives in src/, which Python does not search by default.
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from cv_assistant.main import build_app  # noqa: E402  (must come after the path setup)

app = build_app()
