"""Unit tests for shared AssetMaintenanceSeeder (ERPNext v16.61+ team membership).

``AssetMaintenance.validate_assignee`` requires every task ``assign_to`` user to
appear on the Asset Maintenance Team. The seeder must put those users on the
team (not a lone Administrator row).
"""

from __future__ import annotations

from _seeder_harness import SHARED_SEEDERS, load_seeder_class, payload_from_script, run_seeder

from demostackkit.core.discovery import get_industries_root

SEEDER_PATH = SHARED_SEEDERS / "01_master" / "90_asset_maintenance.py"


def test_asset_maintenance_team_includes_assignees() -> None:
    industry_dir = get_industries_root() / "electrical"
    seeder_cls = load_seeder_class(SEEDER_PATH, "AssetMaintenanceSeeder")
    script = run_seeder(
        seeder_cls,
        industry_dir,
        cache={
            "asset_names": ["CNC Press Brake", "Transformer Oil Filtration Unit"],
            "employee_directory": [
                {"user": "ravi.bhosale@electrical.demo"},
                {"user": "sachin.mane@electrical.demo"},
            ],
            "company_name": "PowerTech Electrical Pvt Ltd",
        },
    )
    assert script, "seeder produced no script"
    payload = payload_from_script(script)

    assignees = {entry["assign_to"] for entry in payload["assets"]}
    assert assignees
    assert set(payload["team_members"]) == assignees
    # Script must sync team members even when the team already exists.
    assert "team.append('maintenance_team_members'" in script
