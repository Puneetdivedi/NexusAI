"""Vector store port for semantic search over embedded documents."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Document:
    id: str
    text: str
    embedding: list[float]
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class SearchHit:
    id: str
    text: str
    score: float


class VectorStore(Protocol):
    async def upsert(self, documents: list[Document]) -> None: ...
    async def search(self, embedding: list[float], top_k: int = 5) -> list[SearchHit]: ...
