"""In-memory vector store using cosine similarity (tests/dev)."""

from __future__ import annotations

import math

from nexus.application.ports.vector_store import Document, SearchHit


def _cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b):
        raise ValueError("Embedding dimensionality mismatch")
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


class InMemoryVectorStore:
    def __init__(self) -> None:
        self._docs: dict[str, Document] = {}

    async def upsert(self, documents: list[Document]) -> None:
        for doc in documents:
            self._docs[doc.id] = doc

    async def search(self, embedding: list[float], top_k: int = 5) -> list[SearchHit]:
        scored = [
            SearchHit(id=doc.id, text=doc.text, score=_cosine(embedding, doc.embedding))
            for doc in self._docs.values()
        ]
        scored.sort(key=lambda hit: hit.score, reverse=True)
        return scored[:top_k]
