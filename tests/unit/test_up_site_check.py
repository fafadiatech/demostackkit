"""Unit tests for site readiness check and extra_apps version resolution in `up.py`."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from demostackkit.cli.commands.up import (
    _create_site_if_needed,
    _fetch_extra_apps,
    _resolve_extra_app_entry,
)
from demostackkit.core.config import AppEntry


def test_resolve_extra_app_entry_maps_hrms_for_v16() -> None:
    hrms = AppEntry(name="hrms", source="frappe", branch="version-15")
    helpdesk = AppEntry(name="helpdesk", source="frappe", branch="v1.28.0")
    telephony = AppEntry(name="telephony", source="frappe")

    assert _resolve_extra_app_entry(hrms, "v16.61.0").branch == "version-16"
    assert _resolve_extra_app_entry(hrms, "v16").branch == "version-16"
    assert _resolve_extra_app_entry(hrms, "v15").branch == "version-15"
    assert _resolve_extra_app_entry(helpdesk, "v16.61.0").branch == "v1.28.0"
    assert _resolve_extra_app_entry(telephony, "v16.61.0").branch is None


def test_fetch_extra_apps_refetches_on_branch_mismatch() -> None:
    from demostackkit.core.config import CompanyConfig, IndustryConfig, SiteConfig
    from demostackkit.erpnext.bench import BenchClient

    config = IndustryConfig(
        name="Test",
        slug="test",
        company=CompanyConfig(name="Test Co", abbr="TC"),
        site=SiteConfig(name="test.localhost"),
        extra_apps=[AppEntry(name="hrms", source="frappe", branch="version-15")],
    )
    bench = MagicMock(spec=BenchClient)
    bench.app_exists_in_bench.return_value = True
    bench.app_branch.return_value = "version-15"

    fetched = _fetch_extra_apps(config, bench, active_version="v16.61.0")

    assert fetched is True
    bench.get_app.assert_called_once()
    called_entry = bench.get_app.call_args[0][0]
    assert called_entry.branch == "version-16"


def test_create_site_if_needed_does_not_treat_not_ready_as_ready(tmp_path: Path) -> None:
    from demostackkit.core.config import CompanyConfig, IndustryConfig, SiteConfig

    (tmp_path / "infra").mkdir()
    (tmp_path / "infra" / ".env").write_text("DB_ROOT_PASSWORD=erpnext\n", encoding="utf-8")

    config = IndustryConfig(
        name="Test",
        slug="test",
        company=CompanyConfig(name="Test Co", abbr="TC"),
        site=SiteConfig(name="test.localhost"),
    )

    not_ready = SimpleNamespace(returncode=0, stdout="not_ready\n", stderr="")
    no_site_cfg = SimpleNamespace(returncode=1, stdout="", stderr="")
    new_site_fail = SimpleNamespace(returncode=1, stdout="", stderr="boom")

    with patch("subprocess.run", side_effect=[not_ready, no_site_cfg, new_site_fail]):
        try:
            _create_site_if_needed(config, tmp_path)
        except RuntimeError as exc:
            assert "bench new-site failed" in str(exc)
        else:
            raise AssertionError("Expected _create_site_if_needed to attempt site creation")
