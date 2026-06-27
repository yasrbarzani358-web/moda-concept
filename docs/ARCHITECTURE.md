# Architecture

Architectural Concept Process is organized as a studio system, not an image bot.

## Runtime Boundaries

- `app/bot`: Telegram UX, commands, callbacks, finite-state prompt editing.
- `app/services`: specialist AI agents and workflow orchestration.
- `app/providers`: provider contract and pluggable AI integrations.
- `app/repositories`: database access and project memory.
- `app/models`: SQLAlchemy persistence models.
- `app/api`: FastAPI health and owner/admin endpoints.
- `app/workers`: reserved for queue consumers, cost tracking jobs, PDF boards, CAD exports, and long-running rendering tasks.

## Provider Contract

Every AI provider must implement:

- `improve_prompt()`
- `generate_image()`
- `generate_diagrams()`
- `analyze_concept()`

The Telegram workflow calls the provider registry, not provider-specific code. This allows GPT Image, Flux, Stable Diffusion, Ideogram, Recraft, Rhino, Grasshopper, CAD, or future engines to be added behind the same interface.

## Project Memory

The database stores:

- users
- projects
- original ideas
- final prompts
- render outputs
- diagrams
- analyses
- provider payloads
- provider configuration and spend counters

## Future Expansion

Recommended next modules:

- queue-backed generation jobs with Redis/RQ or Celery
- provider cost metering middleware
- webhook mode for Telegram production hosting
- PDF board generation service
- Rhino/Grasshopper script provider
- CAD/floor-plan/section generators
- signed asset storage using S3-compatible buckets

