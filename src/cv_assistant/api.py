"""HTTP layer: turns web requests into calls to the CVAssistant and back.

It contains no business rules. It validates the shape of the request, applies the
rate limit and CORS, and translates domain errors into HTTP status codes.
"""

from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from cv_assistant.assistant import (
    AssistantUnavailableError,
    CVAssistant,
    InvalidQuestionError,
    Message,
)
from cv_assistant.rate_limit import RateLimiter

CONTACT_EMAIL = "luissautto07@gmail.com"


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=2000)


class ChatRequest(BaseModel):
    question: str = Field(max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    answer: str


def client_ip(request: Request) -> str:
    """The visitor's IP. Behind Vercel's proxy, the real IP is the first X-Forwarded-For entry."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def create_app(
    assistant: CVAssistant,
    limiter: RateLimiter,
    allowed_origins: list[str],
) -> FastAPI:
    app = FastAPI(title="CV Assistant", docs_url=None, redoc_url=None)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_methods=["POST"],
        allow_headers=["Content-Type"],
    )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/chat")
    def chat(body: ChatRequest, request: Request) -> ChatResponse:
        if not limiter.allow(client_ip(request)):
            raise HTTPException(
                status_code=429,
                detail="You have reached the question limit. Please try again later.",
            )

        history = [Message(message.role, message.content) for message in body.history]
        try:
            answer = assistant.answer(body.question, history)
        except InvalidQuestionError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error
        except AssistantUnavailableError as error:
            raise HTTPException(
                status_code=503,
                detail=(
                    "The assistant is not available right now. "
                    f"You can reach Luis directly at {CONTACT_EMAIL}."
                ),
            ) from error

        return ChatResponse(answer=answer)

    return app
