"""Qdrant-backed vector store (production).

Implements the ``VectorStore`` port. The ``qdrant_client`` import is deferred so this
module loads without the optional dependency installed.
"""

from __future__ import annotations

from nexus.application.ports.vector_store import Document, SearchHit


class QdrantVectorStore:
    def __init__(self, url: str, collection: str, vector_size: int) -> None:
        self._url = url
        self._collection = collection
        self._vector_size = vector_size

    async def upsert(self, documents: list[Document]) -> None:  # pragma: no cover
        from qdrant_client import AsyncQdrantClient
        from qdrant_client.models import PointStruct

        client = AsyncQdrantClient(url=self._url)
        points = [
            PointStruct(id=d.id, vector=d.embedding, payload={"text": d.text, **d.metadata})
            for d in documents
        ]
        await client.upsert(collection_name=self._collection, points=points)

    async def search(
        self, embedding: list[float], top_k: int = 5
    ) -> list[SearchHit]:  # pragma: no cover
        from qdrant_client import AsyncQdrantClient

        client = AsyncQdrantClient(url=self._url)
        results = await client.search(
            collection_name=self._collection, query_vector=embedding, limit=top_k
        )
        return [
            SearchHit(id=str(r.id), text=str(r.payload.get("text", "")), score=r.score)
            for r in results
        ]
