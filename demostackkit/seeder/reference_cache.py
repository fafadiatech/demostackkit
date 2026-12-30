"""Shared reference cache for generated ERPNext documents."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable
from typing import Any


class ReferenceCache:
    """Cache existing or newly generated document names by DocType.

    The cache intentionally stores document identifiers rather than Frappe
    objects, so it can be populated by seeders and safely reused across phases.
    """

    def __init__(self) -> None:
        self._values: dict[str, dict[str, Any]] = defaultdict(dict)

    def add(self, doctype: str, key: str, value: Any) -> None:
        if not doctype.strip() or not key.strip():
            raise ValueError("doctype and key must be non-empty")
        self._values[doctype][key] = value

    def get(self, doctype: str, key: str, default: Any = None) -> Any:
        return self._values.get(doctype, {}).get(key, default)

    def require(self, doctype: str, key: str) -> Any:
        try:
            return self._values[doctype][key]
        except KeyError as exc:
            raise KeyError(f"Reference not cached: {doctype}[{key}]") from exc

    def get_or_create(self, doctype: str, key: str, factory: Callable[[], Any]) -> Any:
        bucket = self._values[doctype]
        if key not in bucket:
            bucket[key] = factory()
        return bucket[key]

    def values(self, doctype: str) -> tuple[Any, ...]:
        return tuple(self._values.get(doctype, {}).values())

    def keys(self, doctype: str) -> tuple[str, ...]:
        return tuple(self._values.get(doctype, {}).keys())

    def snapshot(self) -> dict[str, dict[str, Any]]:
        return {doctype: dict(values) for doctype, values in self._values.items()}

    def load(self, values: dict[str, dict[str, Any]]) -> None:
        self._values = defaultdict(dict, {doctype: dict(items) for doctype, items in values.items()})

    def clear(self, doctype: str | None = None) -> None:
        if doctype is None:
            self._values.clear()
        else:
            self._values.pop(doctype, None)

    def update(self, doctype: str, values: Iterable[tuple[str, Any]]) -> None:
        for key, value in values:
            self.add(doctype, key, value)
