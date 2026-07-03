# NexusAI

**Enterprise AI Operations Platform** — a production-grade modular monolith built with
Clean/Hexagonal Architecture and Domain-Driven Design.

> Rebuilt from scratch. This repository is developed in **14 approved phases**; see
> [`docs/ROADMAP.md`](docs/ROADMAP.md). Phase 1 (Foundation) is the current state.

## Architecture at a glance

```
src/nexus/
├── domain/          # Pure business model. No framework or SDK imports.
├── application/     # Use cases + ports (interfaces to the outside world).
├── infrastructure/  # Adapters: DB, LLM providers, auth, messaging.
└── interface/        # Delivery: FastAPI HTTP, CLI.
apps/
├── api/             # ASGI entrypoint for the HTTP interface.
└── worker/          # Background worker entrypoint (Celery).
```

The **dependency rule** points strictly inward and is enforced automatically by
[import-linter](https://import-linter.readthedocs.io):

```
interface → infrastructure → application → domain
```

The domain layer imports nothing from the outer layers and no third-party framework.

## Key decisions

Recorded as Architecture Decision Records in [`docs/adr/`](docs/adr/):

- **[ADR-0001](docs/adr/0001-modular-monolith.md)** — Modular monolith with Hexagonal + DDD.
- **[ADR-0002](docs/adr/0002-workflow-durability.md)** — LangGraph + Postgres for durable
  workflows; Celery + Redis for background jobs; Temporal deferred behind a port.
- **[ADR-0003](docs/adr/0003-model-router.md)** — LiteLLM behind a `ModelProvider` port;
  Claude (`claude-opus-4-8`) primary, OpenAI fallback.

## Stack

Python 3.12 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Alembic · Qdrant · LangGraph ·
Celery/Redis · LiteLLM · Langfuse · OpenTelemetry/Prometheus/Grafana.
Frontend (later phases): Next.js · TypeScript · Tailwind · shadcn/ui.

## Getting started

```bash
make install   # editable install + dev tooling + pre-commit hooks
make check     # lint + type-check + architecture contracts + tests
```

## License

MIT — see [LICENSE](LICENSE).
