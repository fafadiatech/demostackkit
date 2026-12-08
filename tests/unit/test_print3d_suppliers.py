"""Unit tests for print3d SupplierSeeder."""

from __future__ import annotations

from types import SimpleNamespace

from _seeder_harness import REPO_ROOT, load_seeder_class, run_seeder

SEEDER_PATH = REPO_ROOT / "industries" / "print3d" / "seeders" / "01_master" / "05_suppliers.py"


def _exec_script(script: str, *, existing_groups: set[str] | None = None) -> dict:
    groups = set(existing_groups or set())
    suppliers: set[str] = set()
    inserted: list[tuple[str, str]] = []

    class FakeDoc:
        def __init__(self, payload: dict) -> None:
            self.payload = payload

        def insert(self, *, ignore_permissions: bool = False) -> None:
            dt = self.payload["doctype"]
            if dt == "Supplier Group":
                name = self.payload["supplier_group_name"]
                assert self.payload.get("parent_supplier_group") == "All Supplier Groups"
                groups.add(name)
                inserted.append((dt, name))
            elif dt == "Supplier":
                name = self.payload["supplier_name"]
                grp = self.payload["supplier_group"]
                assert grp in groups, f"Supplier Group {grp!r} missing before Supplier {name!r}"
                suppliers.add(name)
                inserted.append((dt, name))

    def exists(doctype: str, name: str) -> bool:
        if doctype == "Supplier Group":
            return name in groups
        if doctype == "Supplier":
            return name in suppliers
        return False

    fake_frappe = SimpleNamespace(
        db=SimpleNamespace(exists=exists, commit=lambda: None),
        get_doc=lambda payload: FakeDoc(payload),
    )
    exec(compile(script, "<print3d_suppliers>", "exec"), {"frappe": fake_frappe})
    return {"groups": groups, "suppliers": suppliers, "inserted": inserted}


def test_print3d_suppliers_creates_missing_supplier_groups_first() -> None:
    seeder_cls = load_seeder_class(SEEDER_PATH, "SupplierSeeder")
    script = run_seeder(seeder_cls, REPO_ROOT / "industries" / "print3d")
    assert script

    result = _exec_script(script, existing_groups={"All Supplier Groups"})
    assert "Filament Suppliers" in result["groups"]
    assert "Resin Suppliers" in result["groups"]
    assert "Hatchbox Filaments Inc" in result["suppliers"]
    assert len(result["suppliers"]) == 10
