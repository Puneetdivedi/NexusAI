"""Tests for the in-memory cache adapter."""

from __future__ import annotations

from nexus.infrastructure.adapters.cache.in_memory_cache import InMemoryCache


async def test_set_get_delete() -> None:
    cache = InMemoryCache()
    assert await cache.get("k") is None
    await cache.set("k", "v")
    assert await cache.get("k") == "v"
    await cache.delete("k")
    assert await cache.get("k") is None


async def test_delete_missing_key_is_noop() -> None:
    cache = InMemoryCache()
    await cache.delete("absent")  # must not raise
