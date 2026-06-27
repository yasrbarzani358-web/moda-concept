# Architectural Concept Process

Production-oriented Telegram bot scaffold for an AI architectural studio.

The bot is designed around a studio workflow:

`Idea -> Prompt Engineering -> AI Rendering -> Architectural Analysis -> Diagrams -> Design Process -> Presentation`

It is intentionally not a normal image bot. Image generation is only one step in a larger architectural concept process.

## Stack

- Python 3.12
- Aiogram 3
- FastAPI
- PostgreSQL
- Redis
- SQLAlchemy async
- Docker Compose

## Features

- Telegram workflow for ideas, efficient prompts, provider selection, analysis, diagrams, critic review, and presentation text.
- Modular AI provider interface with `generate_image`, `generate_diagrams`, `improve_prompt`, and `analyze_concept`.
- Built-in mock provider for local development.
- Project memory for users, prompts, outputs, analyses, and diagrams.
- FastAPI admin/API surface for health checks, model toggles, costs, users, analytics, and broadcasts.
- Clear service boundaries for future Rhino, Grasshopper, CAD, PDF board, animation, plan, section, and massing integrations.

## Quick Start

For GitHub -> PythonAnywhere deployment, read:

- `GITHUB_TO_PYTHONANYWHERE.md`
- `PYTHONANYWHERE_DEPLOY.md`

1. Copy `.env.example` to `.env`.
2. Fill `BOT_TOKEN` and optional provider API keys.
   - If `AUTO_CLAIM_FIRST_OWNER=true`, the first person who sends `/start` becomes the owner/admin automatically.
   - You can also put your own Telegram user id in `OWNER_TELEGRAM_IDS` to receive new-user notifications and access `/admin`.
   - Do not commit real tokens or API keys.
3. For the API examples you shared, set:

```bash
OPENROUTER_API_KEY=your_rotated_key
ENABLED_PROVIDERS=openrouter,mock
```

4. Start services:

```bash
docker compose up --build
```

5. Run database migrations:

```bash
docker compose exec app alembic upgrade head
```

## Local Development

```bash
python -m venv .venv
pip install -r requirements.txt
cp .env.example .env
python -m app.main bot
```

API mode:

```bash
uvicorn app.main:api_app --reload --host 0.0.0.0 --port 8000
```

## Adding A New AI Provider

Create a provider class that implements `ArchitectureAIProvider`:

```python
class MyProvider(ArchitectureAIProvider):
    name = "my_provider"

    async def improve_prompt(self, request): ...
    async def generate_image(self, request): ...
    async def generate_diagrams(self, request): ...
    async def analyze_concept(self, request): ...
```

Then register it in `app/providers/registry.py`.

No Telegram handler or service code should change when a provider is added.

## Provider Fallback

Set multiple providers in `.env`:

```bash
ENABLED_PROVIDERS=openrouter,gpt_image,flux,ideogram,recraft,mock
```

The bot can show all enabled providers to the user. The workflow supports choosing one provider, generating with all providers, or using `Auto Fallback`, where provider B runs if provider A returns an error.

## Commands

- `/start` studio welcome
- `/projects` list saved projects
- `/open <id>` open project
- `/continue <id>` continue project
- `/delete <id>` delete project
- `/admin` owner dashboard
