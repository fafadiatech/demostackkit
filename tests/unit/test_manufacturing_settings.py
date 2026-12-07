"""Unit tests for shared ManufacturingSettingsSeeder (ERPNext v16.62+)."""

from __future__ import annotations

from types import SimpleNamespace

from _seeder_harness import SHARED_SEEDERS, load_seeder_class, run_seeder

from demostackkit.core.discovery import get_industries_root

SEEDER_PATH = SHARED_SEEDERS / "01_master" / "05_manufacturing_settings.py"


def _exec_script(script: str, *, has_field: bool, initial_value: int = 0) -> dict:
    state = {"value": initial_value, "saved": False, "committed": False}

    class FakeMS:
        enable_operations_and_job_cards = initial_value

        def get(self, key: str) -> int:
            return getattr(self, key, 0)

        def save(self, *, ignore_permissions: bool = False) -> None:
            state["value"] = self.enable_operations_and_job_cards
            state["saved"] = True

    ms = FakeMS()
    fake_frappe = SimpleNamespace(
        db=SimpleNamespace(
            exists=lambda doctype, name: doctype == "DocType" and name == "Manufacturing Settings",
            commit=lambda: state.__setitem__("committed", True),
        ),
        get_meta=lambda doctype: SimpleNamespace(
            has_field=lambda field: has_field and field == "enable_operations_and_job_cards"
        ),
        get_single=lambda doctype: ms,
    )
    exec(compile(script, "<manufacturing_settings>", "exec"), {"frappe": fake_frappe})
    return state


def test_enables_operations_and_job_cards_when_field_present() -> None:
    seeder_cls = load_seeder_class(SEEDER_PATH, "ManufacturingSettingsSeeder")
    script = run_seeder(seeder_cls, get_industries_root() / "jewellery")
    assert script

    state = _exec_script(script, has_field=True, initial_value=0)
    assert state["value"] == 1
    assert state["saved"] is True
    assert state["committed"] is True


def test_noop_when_field_absent_on_v15() -> None:
    seeder_cls = load_seeder_class(SEEDER_PATH, "ManufacturingSettingsSeeder")
    script = run_seeder(seeder_cls, get_industries_root() / "jewellery")
    assert script

    state = _exec_script(script, has_field=False, initial_value=0)
    assert state["saved"] is False


def test_skips_non_manufacturing_industry() -> None:
    seeder_cls = load_seeder_class(SEEDER_PATH, "ManufacturingSettingsSeeder")
    script = run_seeder(seeder_cls, get_industries_root() / "distribution")
    assert script == ""
