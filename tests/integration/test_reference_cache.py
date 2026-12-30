from __future__ import annotations

import pytest

from demostackkit.seeder.reference_cache import ReferenceCache


@pytest.mark.integration
def test_reference_cache_get_or_create_is_reused() -> None:
    cache = ReferenceCache()
    calls = 0

    def create() -> str:
        nonlocal calls
        calls += 1
        return "CUST-0001"

    assert cache.get_or_create("Customer", "primary", create) == "CUST-0001"
    assert cache.get_or_create("Customer", "primary", create) == "CUST-0001"
    assert calls == 1


@pytest.mark.integration
def test_reference_cache_snapshot_and_load() -> None:
    cache = ReferenceCache()
    cache.add("Item", "fabric", "ITEM-001")
    restored = ReferenceCache()
    restored.load(cache.snapshot())
    assert restored.require("Item", "fabric") == "ITEM-001"
    restored.clear("Item")
    assert restored.values("Item") == ()


@pytest.mark.integration
def test_reference_cache_missing_reference_is_actionable() -> None:
    with pytest.raises(KeyError, match="Reference not cached"):
        ReferenceCache().require("Customer", "missing")
