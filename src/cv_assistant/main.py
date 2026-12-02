"""Composition root: the only place where the real pieces are created and connected."""

import os
from pathlib import Path

import anthropic
from dotenv import load_dotenv
from fastapi import FastAPI

from cv_assistant.api import create_app
from cv_assistant.assistant import CVAssistant
from cv_assistant.claude_model import ClaudeModel
from cv_assistant.config import Settings
from cv_assistant.knowledge import MarkdownKnowledgeBase
from cv_assistant.rate_limit import RateLimiter

KNOWLEDGE_FOLDER = Path(__file__).resolve().parents[2] / "knowledge"
ONE_HOUR = 3600
# The SDK waits up to 10 minutes by default. A visitor won't wait that long, and the
# serverless function would be killed first, so we give up sooner and show the fallback.
API_TIMEOUT_SECONDS = 60
API_MAX_RETRIES = 1


def build_app() -> FastAPI:
    load_dotenv()  # Reads .env when running locally; on Vercel the variables already exist.
    settings = Settings.from_env(os.environ)

    client = anthropic.Anthropic(
        api_key=settings.anthropic_api_key,
        timeout=API_TIMEOUT_SECONDS,
        max_retries=API_MAX_RETRIES,
    )
    model = ClaudeModel(client, model=settings.claude_model)
    assistant = CVAssistant(MarkdownKnowledgeBase(KNOWLEDGE_FOLDER), model)
    limiter = RateLimiter(max_requests=settings.max_requests_per_hour, window_seconds=ONE_HOUR)

    return create_app(assistant, limiter, settings.allowed_origins)
