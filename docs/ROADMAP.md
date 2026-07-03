# NexusAI Build Roadmap

Built in 14 approved phases. Each phase is committed and reviewed before the next begins.

| # | Phase | Status |
|---|-------|--------|
| 1 | Foundation — scaffold, layering, dependency rule, ADRs, tooling | ✅ current |
| 2 | Domain model — identity & workflow aggregates, shared kernel | ⏳ |
| 3 | Auth — Auth0 behind an `AuthProvider` port, local JWT dev path | ⏳ |
| 4 | Database — SQLAlchemy 2 + Alembic, Postgres (Docker Compose) | ⏳ |
| 5 | Application services — use cases, unit of work | ⏳ |
| 6 | HTTP interface — FastAPI routers, DI container, error mapping | ⏳ |
| 7 | Model provider — LiteLLM behind `ModelProvider`, router + fallback | ⏳ |
| 8 | Agent runtime — tools, retries, definitions | ⏳ |
| 9 | Workflow orchestration — LangGraph + Postgres checkpointer | ⏳ |
| 10 | Background jobs — Celery + Redis worker | ⏳ |
| 11 | Vector store & knowledge — Qdrant adapter | ⏳ |
| 12 | Observability — OTel, Langfuse, Prometheus/Grafana | ⏳ |
| 13 | Packaging & deploy — Docker, docker-compose, CI | ⏳ |
| 14 | Frontend — Next.js/TS/Tailwind/shadcn console | ⏳ |
