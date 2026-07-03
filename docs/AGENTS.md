# Working in this repo (for humans and agents)

## Layout
- `src/nexus/{domain,application,infrastructure,interface}` — the four layers.
- `apps/{api,worker}` — deployable entrypoints.
- `tests/{unit,integration,api}` — fast unit tests, DB integration tests, HTTP tests.

## The one rule that matters
Dependencies point inward: `interface → infrastructure → application → domain`.
The domain imports no framework. This is enforced by import-linter (`make arch`); a
violating import fails CI. Put new ports in `application`, new adapters in
`infrastructure`, and wire them in `interface/http/container.py` — the single
composition root.

## Local workflow
```bash
make install     # editable install + dev tooling
make check       # ruff + mypy + import-linter + pytest  (run before every commit)
```

## Conventions
- Optional heavy backends (LangGraph, LiteLLM, Celery, Qdrant, OTel) live behind the
  `[prod]` extra and their adapters **defer** those imports, so the package stays
  importable and testable without them. Each has a stdlib/in-memory default.
- Use cases raise semantic errors (`NotFoundError`, `PermissionDeniedError`, …); the
  HTTP layer maps them to status codes in `interface/http/errors.py`.
- Tests default to in-memory adapters and SQLite; set `NEXUS_TEST_DATABASE_URL` to run
  integration tests against the Compose Postgres.
