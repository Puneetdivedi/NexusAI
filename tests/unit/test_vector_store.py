"""Tests for the in-memory vector store."""

from __future__ import annotations

import pytest

from nexus.application.ports.vector_store import Document
from nexus.infrastructure.adapters.vector.in_memory_vector_store import InMemoryVectorStore


async def test_search_ranks_by_cosine_similarity() -> None:
    store = InMemoryVectorStore()
    await store.upsert(
        [
            Document(id="a", text="aligned", embedding=[1.0, 0.0]),
            Document(id="b", text="orthogonal", embedding=[0.0, 1.0]),
            Document(id="c", text="opposite", embedding=[-1.0, 0.0]),
        ]
    )
    hits = await store.search([1.0, 0.0], top_k=2)
    assert [h.id for h in hits] == ["a", "b"]
    assert hits[0].score == pytest.approx(1.0)


async def test_upsert_replaces_by_id() -> None:
    store = InMemoryVectorStore()
    await store.upsert([Document(id="a", text="v1", embedding=[1.0, 0.0])])
    await store.upsert([Document(id="a", text="v2", embedding=[1.0, 0.0])])
    hits = await store.search([1.0, 0.0], top_k=5)
    assert len(hits) == 1
    assert hits[0].text == "v2"


async def test_dimension_mismatch_raises() -> None:
    store = InMemoryVectorStore()
    await store.upsert([Document(id="a", text="x", embedding=[1.0, 0.0])])
    with pytest.raises(ValueError):
        await store.search([1.0, 0.0, 0.0])
