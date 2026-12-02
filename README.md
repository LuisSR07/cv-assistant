# CV Assistant

[![Tests](https://github.com/LuisSR07/cv-assistant/actions/workflows/tests.yml/badge.svg)](https://github.com/LuisSR07/cv-assistant/actions/workflows/tests.yml)

An AI assistant that answers recruiters' questions about my professional background. It runs as a chat on my [portfolio](https://luissr07.github.io) and is powered by the Anthropic Claude API.

**Live demo:** [luissr07.github.io](https://luissr07.github.io) (chat button, bottom right). Try asking in English, German or Spanish.

It only uses facts from a knowledge base that I wrote and reviewed. When the answer is not there, it says so and points to my email instead of guessing. It replies in the visitor's language and declines questions that are not about my work, including attempts to override its instructions.

## How it works

```
Portfolio (GitHub Pages)  ->  FastAPI backend  ->  Claude API
     chat widget              keeps the API key,
                              validates and rate-limits
```

The knowledge base is a set of Markdown files in `knowledge/`. It is small (about 1,500 tokens), so the whole of it is sent with every question instead of retrieving fragments. That is simpler and more accurate at this size. The source of facts sits behind a `KnowledgeBase` interface, so a retrieval-based implementation could replace it without touching the rest of the code.

The code follows a ports-and-adapters layout. The core use case does not know about HTTP or about which AI provider is used; both are plugged in from outside.

```
src/cv_assistant/
  assistant.py      Use case: validation and conversation history rules
  prompts.py        Instructions that define the assistant's behaviour
  knowledge.py      KnowledgeBase interface and Markdown implementation
  claude_model.py   Adapter for the Anthropic API
  api.py            FastAPI endpoints, CORS and error mapping
  rate_limit.py     Per-visitor request limit
  config.py         Settings from environment variables
  main.py           Composition root: builds the real application
```

## Security and cost control

- The API key lives only on the server, in an environment variable.
- CORS only allows requests from the portfolio.
- Each visitor can ask a limited number of questions per hour.
- Request size, conversation length and reply length are capped.
- Conversation history sent by the browser is validated, so it cannot inject system instructions.
- Calls to Claude time out after 60 seconds, and the visitor gets a friendly fallback with my email.
- The app refuses to start without an API key, and the key is never printed in logs.
- A monthly spend limit is set in the Anthropic Console as the final safeguard.

## Getting started

Requires Python 3.13 and an Anthropic API key.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # then add your API key to .env
uvicorn app:app --reload
```

The API is then available at `http://localhost:8000`:

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"question": "What experience does Luis have with Microsoft 365?"}'
```

## Deployment

The backend runs on Vercel. `app.py` is the entry point Vercel looks for: it only builds the app from `src/`. The only required environment variable is `ANTHROPIC_API_KEY`; the others in `.env.example` have safe defaults.

## Tests

```bash
pytest
```

The suite is written test-first, in Given/When/Then style. Tests never call the real API: the language model is replaced by a fake, and time-based rules use a fake clock. They run on every push with GitHub Actions.

## Author

Luis Sautto · [Portfolio](https://luissr07.github.io) · [LinkedIn](https://www.linkedin.com/in/luis-sautto-rivera)
