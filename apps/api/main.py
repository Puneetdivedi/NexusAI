"""ASGI entrypoint for the HTTP API.

Run with: ``uvicorn apps.api.main:app --reload`` (uvicorn ships in the ``prod`` extra).
"""

from __future__ import annotations

from nexus.interface.http.app import create_app

app = create_app()


def main() -> None:  # pragma: no cover - manual launch helper
    import uvicorn

    uvicorn.run("apps.api.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":  # pragma: no cover
    main()
