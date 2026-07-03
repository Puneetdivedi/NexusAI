# NexusAI

**An Enterprise AI Operations Platform** — a production-grade backend (plus a web
console) for running, orchestrating, and observing LLM-powered agents and multi-step AI
workflows on behalf of organizations, teams, and projects.

It is built as a **modular monolith** using **Clean / Hexagonal Architecture** and
**Domain-Driven Design**, so the business logic is completely isolated from frameworks
and can be tested, reasoned about, and later split into services without a rewrite.

---

## Table of contents

1. [What this project is for](#what-this-project-is-for)
2. [What it can do today](#what-it-can-do-today)
3. [Architecture & the one rule](#architecture--the-one-rule)
4. [How a request flows through the code](#how-a-request-flows-through-the-code)
5. [Complete file map — what every file does](#complete-file-map--what-every-file-does)
6. [Technology stack](#technology-stack)
7. [Getting started](#getting-started)
8. [Configuration](#configuration)
9. [Testing & quality gates](#testing--quality-gates)
10. [Deployment](#deployment)
11. [Design decisions & further reading](#design-decisions--further-reading)
12. [License](#license)

---

## What this project is for

Organizations increasingly want to run AI **agents** and **workflows** (chains of LLM
calls, tool use, and retrieval) as a governed, observable, multi-tenant service — not as
one-off scripts. NexusAI is the backend platform for exactly that. It provides:

- **Identity & access** — users, organizations, teams, projects, and role-based access
  control (RBAC), with pluggable authentication (Auth0 in production, local JWT for dev).
- **A model abstraction** — call Claude / OpenAI / others through one interface, with
  automatic failover, so business code never depends on a vendor SDK.
- **An agent runtime** — define agents (prompt + model + tools) and run them with
  built-in retry/backoff.
- **Durable workflows** — orchestrate multi-step graphs (e.g. a research pipeline) that
  can survive restarts via a checkpointer.
- **Knowledge / retrieval** — a vector store for semantic search over embedded documents.
- **Operational surface** — a FastAPI HTTP API, background workers, metrics, tracing,
  and structured logging.

The guiding principle: **every external concern (database, LLM vendor, auth provider,
queue, vector DB) sits behind a port (interface), and the pure business rules depend on
nothing but themselves.** That is what makes the system swappable and durable.

## What it can do today

The platform is built and verified end-to-end. Working slices you can exercise now:

- `POST /auth/register` and `POST /auth/login` → issues a signed JWT.
- `POST /workflows` (authenticated) → runs a registered graph (`echo` or `research`),
  persists the run, records success/failure, and returns the result.
- `GET /workflows/{id}` → fetch a run's status.
- `GET /health` and `GET /metrics` (Prometheus exposition).
- A **Next.js console** (`apps/web`) that signs in and starts a research run.

Heavy production backends (LangGraph, LiteLLM, Celery, Qdrant, OpenTelemetry, Auth0) are
wired behind ports with **deferred imports** and lightweight defaults (an echo model, an
in-process orchestrator, in-memory stores), so the whole system runs and is fully tested
**without** those dependencies installed. Install the `[prod]` extra to switch the real
backends on — no business code changes.

## Architecture & the one rule

Four layers, with dependencies pointing **strictly inward**:

```
┌──────────────────────────────────────────────────────────────┐
│  interface      HTTP delivery (FastAPI): routers, DI, errors   │
│    │            depends on ↓                                    │
│  infrastructure Adapters: SQLAlchemy, Redis, LLMs, auth, …      │
│    │            depends on ↓                                    │
│  application    Use cases + PORTS (interfaces to the outside)   │
│    │            depends on ↓                                    │
│  domain         Pure business model. Imports NOTHING external.  │
└──────────────────────────────────────────────────────────────┘

           interface → infrastructure → application → domain
```

- **domain** — entities, value objects, aggregates, domain events, invariants. No
  framework, no SDK, no I/O. Just business rules.
- **application** — orchestrates the domain to fulfil use cases. Declares **ports**
  (`Protocol` interfaces) for everything it needs from the outside world.
- **infrastructure** — **adapters** that implement those ports using real technology
  (SQLAlchemy, Redis, LiteLLM, JWT, …).
- **interface** — turns transport (HTTP) into use-case calls and wires everything
  together in one composition root.

**This rule is not a guideline — it is enforced by [import-linter](https://import-linter.readthedocs.io)
in CI.** A commit that makes the domain import a framework, or points a dependency
outward, fails the build. See [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).

## How a request flows through the code

Example: a client starts a workflow. The numbers show which file handles each step.

```
HTTP POST /workflows  { project_id, graph_name, inputs }
   │
1. interface/http/middleware.py     → assign X-Request-ID (correlation)
2. interface/http/dependencies.py   → authenticate bearer token via AuthProvider port,
                                       build a WorkflowService with a fresh Unit of Work
3. interface/http/routers/workflows.py → call service.start(cmd), then record a metric
   │
4. application/workflows/services.py → create a WorkflowRun aggregate,
                                        persist it (Unit of Work port),
                                        drive its state machine (start → succeed/fail),
                                        delegate execution to the WorkflowOrchestrator port
   │
5. domain/workflows/run.py          → enforce the run's status transitions (invariants)
6. infrastructure/adapters/workflow/in_process.py → run the registered graph
7. infrastructure/adapters/workflow/graphs/research.py → call the ModelProvider port
8. infrastructure/adapters/llm/echo_provider.py (or model_router → litellm) → produce output
   │
9. application/workflows/services.py → persist the final run state
   │
   ← WorkflowRunView (JSON). Errors raised by use cases are mapped to HTTP status codes
     by interface/http/errors.py.
```

Notice steps 4–5 (the actual logic) touch **no framework** — they only use ports and the
domain. Steps 6–8 are swappable adapters chosen in the composition root
(`interface/http/container.py`).

## Complete file map — what every file does

### Root / tooling

| File | Purpose |
|------|---------|
| `pyproject.toml` | Project metadata, dependencies, the `[prod]`/`[dev]` extras, and config for ruff, mypy, pytest, and **the import-linter architecture contracts**. |
| `Makefile` | Developer shortcuts: `make install`, `lint`, `type`, `test`, `arch`, `check`. |
| `.pre-commit-config.yaml` | Pre-commit hooks: ruff (lint+format) and import-linter. |
| `.env.example` | Every `NEXUS_`-prefixed environment variable, documented. Copy to `.env`. |
| `.gitignore` / `.gitattributes` | Ignore build artifacts/secrets; normalize line endings to LF. |
| `.dockerignore` | Keep build context lean for Docker images. |
| `alembic.ini` | Alembic (DB migrations) configuration; the URL is injected from settings. |
| `docker-compose.yml` | Local stack: Postgres, Redis, Qdrant, the API, and the worker. |
| `LICENSE` | MIT license. |

### `docs/` — documentation & decisions

| File | Purpose |
|------|---------|
| `docs/ARCHITECTURE.md` | The layering, the dependency rule, and why it's a monolith. |
| `docs/ROADMAP.md` | The 14 build phases and their status (all complete). |
| `docs/AGENTS.md` | How to work in the repo (for humans and AI agents). |
| `docs/SECURITY.md` | Auth, secrets, password hashing, transport, reporting. |
| `docs/adr/0001-modular-monolith.md` | ADR: modular monolith + Hexagonal + DDD. |
| `docs/adr/0002-workflow-durability.md` | ADR: LangGraph + Postgres; Celery + Redis; Temporal deferred. |
| `docs/adr/0003-model-router.md` | ADR: LiteLLM behind a `ModelProvider` port; Claude primary, OpenAI fallback. |

### `src/nexus/domain/` — the pure business model (no framework imports)

| File | Purpose |
|------|---------|
| `shared/entity.py` | `Entity[ID]` base — identity-based equality/hashing; `new_id()`. |
| `shared/errors.py` | `DomainError` / `InvariantViolation` — business-rule violations. |
| `shared/events.py` | `DomainEvent` base for things that happened in the model. |
| `identity/value_objects.py` | `Email`, `Slug` — self-validating, immutable values. |
| `identity/roles.py` | `Role` and `Permission` enums + the RBAC mapping. |
| `identity/user.py` | `User` aggregate (register, activate/deactivate, password hash). |
| `identity/organization.py` | `Organization` aggregate + `Membership`; enforces "at least one owner". |
| `identity/team.py` | `Team` entity — a group of users within an org. |
| `identity/project.py` | `Project` entity — a workspace that owns workflows. |
| `identity/events.py` | Identity domain events (e.g. `UserRegistered`). |
| `workflows/status.py` | `WorkflowStatus` enum + the legal state-machine transitions. |
| `workflows/run.py` | `WorkflowRun` aggregate — enforces the lifecycle, buffers events. |
| `workflows/events.py` | Workflow domain events (started/finished). |
| `agents/definition.py` | `AgentDefinition` value object (prompt + model + tools). |
| `agents/policies.py` | `RetryPolicy` value object (attempts + exponential backoff). |

### `src/nexus/application/` — use cases + ports

| File | Purpose |
|------|---------|
| `errors.py` | Use-case errors: `NotFoundError`, `PermissionDeniedError`, `AuthenticationFailedError`, `ConflictError`. |
| `ports/auth.py` | `PasswordHasher`, `TokenService`, `AuthProvider` ports + auth data types. |
| `ports/repository.py` | Repository ports for User / Organization / WorkflowRun. |
| `ports/unit_of_work.py` | `UnitOfWork` port — the transactional boundary. |
| `ports/clock.py` | `Clock` port — abstracts "now" for deterministic tests. |
| `ports/cache.py` | `Cache` port — async key/value with TTL. |
| `ports/model_provider.py` | `ModelProvider` port + `ChatMessage`/`CompletionRequest`/`CompletionResponse`. |
| `ports/vector_store.py` | `VectorStore` port + `Document`/`SearchHit`. |
| `ports/tracer.py` | `Tracer`/`Span` ports for distributed tracing. |
| `identity/dtos.py` | Command/view DTOs for identity (register, login, org, tokens). |
| `identity/services.py` | `IdentityService` — register, login→JWT, create org, RBAC-guarded add-member. |
| `workflows/ports.py` | `WorkflowOrchestrator` port (+ `UnknownGraphError`). |
| `workflows/dtos.py` | Command/view DTOs for workflows. |
| `workflows/services.py` | `WorkflowService` — the persist→start→execute→finish lifecycle. |
| `agents/ports.py` | `Tool` port (string in / string out). |
| `agents/dtos.py` | `AgentResult` DTO. |
| `agents/retry.py` | `retry_async` — runs an operation under a `RetryPolicy`. |
| `agents/runtime.py` | `AgentRuntime` — runs a definition against the `ModelProvider`. |

### `src/nexus/infrastructure/` — adapters (implement the ports)

| File | Purpose |
|------|---------|
| `config/settings.py` | Typed `Settings` from `NEXUS_` env vars (pydantic-settings). |
| `adapters/system_clock.py` | `SystemClock` (real time) and `FixedClock` (tests). |
| `adapters/security/pbkdf2_hasher.py` | Stdlib PBKDF2 password hasher (dev default). |
| `adapters/security/jwt_token_service.py` | Stdlib HS256 JWT issue/verify (dev default). |
| `adapters/security/local_jwt_auth_provider.py` | Verifies our own JWTs (dev `AuthProvider`). |
| `adapters/security/auth0_auth_provider.py` | Auth0 OIDC provider (prod; deferred `jose`/`httpx`). |
| `adapters/persistence/in_memory.py` | In-memory repositories + Unit of Work (tests/dev). |
| `adapters/persistence/sqlalchemy/base.py` | Declarative ORM base. |
| `adapters/persistence/sqlalchemy/models.py` | ORM row models (kept separate from aggregates). |
| `adapters/persistence/sqlalchemy/engine.py` | Async engine + session factory. |
| `adapters/persistence/sqlalchemy/repositories.py` | SQLAlchemy repos mapping rows ↔ domain. |
| `adapters/persistence/sqlalchemy/unit_of_work.py` | One DB transaction per `async with`. |
| `adapters/llm/echo_provider.py` | Deterministic echo model (dev/tests default). |
| `adapters/llm/litellm_provider.py` | LiteLLM-backed provider (prod; deferred import). |
| `adapters/llm/model_router.py` | Primary→fallback routing over `ModelProvider`. |
| `adapters/workflow/in_process.py` | Runs registered async graphs directly (dev/tests). |
| `adapters/workflow/langgraph_orchestrator.py` | LangGraph + Postgres checkpointer (prod; deferred). |
| `adapters/workflow/graphs/research.py` | A plan→synthesize research graph over the model port. |
| `adapters/agents/registry.py` | In-memory registry of agent definitions. |
| `adapters/agents/tools.py` | Built-in tools (`uppercase`, `word_count`). |
| `adapters/cache/in_memory_cache.py` | In-memory cache (tests/dev). |
| `adapters/cache/redis_cache.py` | Redis-backed cache (prod). |
| `adapters/vector/in_memory_vector_store.py` | Cosine-similarity vector store (tests/dev). |
| `adapters/vector/qdrant_store.py` | Qdrant vector store (prod; deferred import). |
| `adapters/tasks/celery_app.py` | Celery app factory (prod; deferred import). |
| `adapters/observability/noop_tracer.py` | No-op tracer (default when OTel isn't configured). |
| `observability/metrics.py` | Prometheus registry + counters/histograms + `render_metrics`. |
| `observability/context.py` | Request-id propagation via `contextvars`. |
| `logging/setup.py` | structlog JSON logging that injects the request id. |

### `src/nexus/interface/http/` — HTTP delivery (FastAPI)

| File | Purpose |
|------|---------|
| `app.py` | The FastAPI app factory: configures logging, wires the container, middleware, error handlers, and routers. |
| `container.py` | **Composition root** — the one place adapters are chosen and bound to ports (`build_container` for prod, `build_test_container` for tests). |
| `dependencies.py` | FastAPI dependencies: build per-request services, resolve the current user. |
| `security.py` | HTTP bearer-token scheme. |
| `middleware.py` | Correlation-id middleware (sets `X-Request-ID` + context). |
| `errors.py` | Maps domain/application errors → HTTP status codes. |
| `routers/health.py` | `GET /health`. |
| `routers/metrics.py` | `GET /metrics` (Prometheus). |
| `routers/auth.py` | `POST /auth/register`, `POST /auth/login`. |
| `routers/workflows.py` | `POST /workflows`, `GET /workflows/{id}` (auth-protected). |

### `apps/` — deployable entrypoints

| File | Purpose |
|------|---------|
| `apps/api/main.py` | ASGI entrypoint: `app = create_app()`. Run with uvicorn. |
| `apps/worker/main.py` | Celery worker entrypoint (builds the Celery app lazily). |

### `migrations/` — Alembic database migrations

| File | Purpose |
|------|---------|
| `migrations/env.py` | Async Alembic environment; uses app settings + ORM metadata. |
| `migrations/script.py.mako` | Template for new migration files. |
| `migrations/versions/0001_initial_schema.py` | Initial schema: users, organizations, memberships, workflow_runs. |

### `tests/` — the safety net

| Path | Purpose |
|------|---------|
| `tests/conftest.py` | DB fixture — in-memory SQLite by default, Postgres via `NEXUS_TEST_DATABASE_URL`. |
| `tests/unit/` | Fast, isolated tests for domain, application services, agents, LLM router, vector store, cache, observability. |
| `tests/integration/test_sqlalchemy_identity.py` | Repositories + Unit of Work against a real (SQLite/Postgres) DB. |
| `tests/api/` | End-to-end HTTP tests via FastAPI's `TestClient` (health, auth, workflows). |

### `apps/web/` — Next.js operations console

| File | Purpose |
|------|---------|
| `package.json` / `tsconfig.json` | Node deps and TypeScript config. |
| `next.config.mjs` | Next.js config; proxies `/api/*` → the FastAPI backend. |
| `tailwind.config.ts` / `postcss.config.mjs` / `app/globals.css` | Tailwind styling setup. |
| `app/layout.tsx` | Root layout. |
| `app/page.tsx` | The console: sign in, then start a research workflow and view the result. |
| `components/ui/button.tsx` | shadcn/ui-style Button. |
| `lib/api.ts` | Typed client for the backend (register/login/startWorkflow). |
| `README.md` | Frontend-specific run instructions. |

### `.github/workflows/ci.yml`

Continuous integration: on every push/PR it runs the full gate — ruff lint + format
check, mypy (strict), import-linter (architecture contracts), and pytest.

## Technology stack

**Backend:** Python 3.12+, FastAPI, Pydantic v2, SQLAlchemy 2 (async) + Alembic,
LangGraph, Celery, Redis, LiteLLM, Qdrant, structlog, Prometheus/OpenTelemetry.
**Frontend:** Next.js (App Router), TypeScript, Tailwind CSS, shadcn/ui.
**Tooling:** ruff, mypy (strict), pytest, import-linter, pre-commit.

## Getting started

```bash
# From the repo root
make install        # editable install + dev tooling + pre-commit hooks
make check          # ruff + mypy + import-linter + pytest  (run before committing)

# Run the API (dev)
uvicorn apps.api.main:app --reload      # http://localhost:8000  (docs at /docs)

# Run the console
cd apps/web && npm install && npm run dev   # http://localhost:3000
```

To use the real production backends (Postgres, Redis, Qdrant, LangGraph, LiteLLM,
Celery, Auth0), install the extra and bring up the stack:

```bash
pip install -e ".[prod]"
docker compose up -d          # postgres, redis, qdrant, api, worker
alembic upgrade head          # apply migrations
```

## Configuration

All configuration is injected via `NEXUS_`-prefixed environment variables — nothing is
hardcoded. Copy `.env.example` to `.env` and fill in. Key variables:

| Variable | Meaning |
|----------|---------|
| `NEXUS_ENV` | `development` / `production`. |
| `NEXUS_DATABASE_URL` | Async SQLAlchemy URL (`postgresql+asyncpg://…`). |
| `NEXUS_REDIS_URL` | Redis URL for cache/broker. |
| `NEXUS_JWT_SECRET` | Signing secret for dev JWTs — **set a strong value outside dev.** |
| `NEXUS_OAUTH_ISSUER` / `_CLIENT_ID` / `_CLIENT_SECRET` | Auth0 (production auth). |
| `NEXUS_MODEL_PRIMARY` / `NEXUS_MODEL_FALLBACK` | Model routing (default `claude-opus-4-8` → `gpt-4o`). |

## Testing & quality gates

`make check` runs everything CI runs:

- **ruff** — linting + formatting.
- **mypy --strict** — full static typing.
- **import-linter** — the architecture contracts (layering + domain purity).
- **pytest** — unit, integration, and API tests.

Tests default to in-memory adapters and SQLite so the whole suite runs with no external
services. Point `NEXUS_TEST_DATABASE_URL` at the Compose Postgres to run integration
tests against a real database.

## Deployment

`docker compose up` builds and runs the API and worker (multi-stage Dockerfiles in
`deploy/docker/`) alongside Postgres, Redis, and Qdrant. The images install the `[prod]`
extra, so the real backends are active. CI must be green before deploy.

## Design decisions & further reading

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — layers and the dependency rule.
- [`docs/adr/`](docs/adr/) — the "why" behind the big choices (monolith, workflow
  durability, model router).
- [`docs/AGENTS.md`](docs/AGENTS.md) — conventions for contributing.
- [`docs/SECURITY.md`](docs/SECURITY.md) — the security model.

## License

MIT — see [LICENSE](LICENSE).
