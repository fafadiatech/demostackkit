"""Warehouse parents must be group warehouses (ERPNext v16.61+).

erpnext#61565 / #60201 reject inserting a Warehouse whose parent_warehouse
is a ledger (is_group=0). Industry seeders historically nested Dispatch Area
under Finished Goods Store, but FG Store is a stock ledger used by opening
stock / manufacturing — it cannot be a group. Parents must therefore be the
company's All Warehouses group (or another explicitly-grouped node).
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from demostackkit.core.discovery import IndustryRegistry, get_industries_root


def _warehouse_seeders() -> list[Path]:
    root = get_industries_root()
    return sorted(root.glob("*/seeders/01_master/06_warehouses.py"))


@pytest.mark.parametrize(
    "seeder_path", _warehouse_seeders(), ids=lambda p: p.parent.parent.parent.name
)
def test_dispatch_and_child_warehouses_parent_under_group(seeder_path: Path) -> None:
    """No industry warehouse seeder may parent under a sibling ledger name."""
    source = seeder_path.read_text(encoding="utf-8")
    # Catch the historical broken pattern: parent = Finished Goods Store - {abbr}
    assert "Finished Goods Store - {abbr}" not in source, (
        f"{seeder_path}: parent_warehouse must not be Finished Goods Store "
        "(ledger); use All Warehouses - {{abbr}} (group) instead"
    )


@pytest.mark.parametrize(
    "seeder_path", _warehouse_seeders(), ids=lambda p: p.parent.parent.parent.name
)
def test_warehouse_list_parents_are_all_warehouses_or_is_group(seeder_path: Path) -> None:
    """Every parent_warehouse in the seeder's warehouse list is a group root."""
    source = seeder_path.read_text(encoding="utf-8")
    tree = ast.parse(source)

    # Find the warehouses = [ {...}, ... ] assignment inside _seed_for_company / run
    parents: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "warehouses":
                if isinstance(node.value, ast.List):
                    for elt in node.value.elts:
                        if not isinstance(elt, ast.Dict):
                            continue
                        for key, val in zip(elt.keys, elt.values, strict=True):
                            if isinstance(key, ast.Constant) and key.value == "parent_warehouse":
                                parents.append(ast.unparse(val))

    assert parents, f"{seeder_path}: expected a warehouses = [...] list"
    for parent in parents:
        assert "All Warehouses" in parent, (
            f"{seeder_path}: parent_warehouse {parent!r} is not All Warehouses "
            "(required group parent under ERPNext v16.61+)"
        )


def test_electrical_industry_is_discoverable() -> None:
    registry = IndustryRegistry.from_root(get_industries_root())
    assert "electrical" in registry.slugs()
