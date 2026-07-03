# ADR-0002: Durable workflows and background jobs

- **Status:** Accepted
- **Date:** 2026-07-02

## Context

Agent workflows are long-running and must survive process restarts, retries, and
partial failure. We also need ordinary asynchronous background jobs (emails, indexing).

## Decision

Use **LangGraph** with a **Postgres checkpointer** for durable, resumable agent
workflows. Use **Celery + Redis** for fire-and-forget background jobs. Access
orchestration through a `WorkflowOrchestrator` **port** so the engine stays swappable;
**Temporal** is deferred but can be adopted behind the same port without touching the
application layer.

## Consequences

- Workflow state is persisted and resumable; no bespoke state machine to maintain.
- Two mechanisms (LangGraph vs Celery) — the port keeps the choice explicit at call sites.
- Postgres becomes a dependency of workflow durability (see ADR-0004, Phase 4).
