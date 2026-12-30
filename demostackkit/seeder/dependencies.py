"""Build DocType creation order from inspected Frappe metadata."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from demostackkit.seeder.schema import DocTypeSchema


@dataclass(frozen=True)
class DependencyPlan:
    """Dependency information for a selected set of DocTypes."""

    order: tuple[str, ...]
    dependencies: dict[str, tuple[str, ...]]
    external_dependencies: dict[str, tuple[str, ...]]


class DependencyCycleError(ValueError):
    """Raised when selected DocTypes contain a dependency cycle."""

    def __init__(self, cycles: Iterable[str]) -> None:
        self.doctypes = tuple(sorted(set(cycles)))
        super().__init__("DocType dependency cycle detected: " + ", ".join(self.doctypes))


class DependencyAnalyzer:
    """Analyse Link fields and return a deterministic master-first order.

    A DocType depends on the target of each Link field. Child Table fields are
    retained by SchemaInspector but are not treated as independent prerequisites:
    Frappe creates child rows as part of their parent document.
    """

    def analyze(self, schemas: Iterable[DocTypeSchema]) -> DependencyPlan:
        by_name = {schema.name: schema for schema in schemas}
        selected = set(by_name)
        dependencies: dict[str, set[str]] = {}
        external: dict[str, set[str]] = {}

        for name, schema in by_name.items():
            links = {
                item.options
                for item in schema.fields
                if item.fieldtype == "Link" and item.options
            }
            dependencies[name] = links & selected - {name}
            external[name] = links - selected

        remaining = {name: set(items) for name, items in dependencies.items()}
        ordered: list[str] = []
        while remaining:
            ready = sorted(name for name, deps in remaining.items() if not deps)
            if not ready:
                raise DependencyCycleError(remaining)
            for name in ready:
                ordered.append(name)
                remaining.pop(name)
            for deps in remaining.values():
                deps.difference_update(ready)

        return DependencyPlan(
            order=tuple(ordered),
            dependencies={name: tuple(sorted(items)) for name, items in dependencies.items()},
            external_dependencies={name: tuple(sorted(items)) for name, items in external.items()},
        )
