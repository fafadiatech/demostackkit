"""Unit tests for `demostackkit use <version>` (ref #73).

Patch-level pins (e.g. v16.61.0) let ERPNEXT_VERSION target an exact
frappe/erpnext image tag rather than just the bare major (v15/v16). These
tests exercise the version validation and .env rewrite logic directly,
without touching Docker.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import typer

from demostackkit.cli.commands.use import SUPPORTED_VERSIONS, _read_version, _write_version, use

VALID_VERSIONS = ["v14", "v15", "v16", "v16.60", "v16.60.0", "v16.61.0", "v15.1.3"]
INVALID_VERSIONS = ["16", "v", "va16", "v16.", "v16.60.0.1", "v16-60"]


@pytest.mark.parametrize("version", VALID_VERSIONS)
def test_accepts_dotted_and_bare_versions(version: str, tmp_path: Path) -> None:
    (tmp_path / "infra").mkdir()
    (tmp_path / "industries").mkdir()
    env_file = tmp_path / "infra" / ".env"
    env_file.write_text("ERPNEXT_VERSION=unknown\n", encoding="utf-8")

    import demostackkit.core.discovery as discovery

    original = discovery.get_industries_root
    discovery.get_industries_root = lambda: tmp_path / "industries"
    try:
        use(version)
    finally:
        discovery.get_industries_root = original

    assert _read_version(env_file) == version


@pytest.mark.parametrize("version", INVALID_VERSIONS)
def test_rejects_malformed_versions(version: str, tmp_path: Path) -> None:
    (tmp_path / "infra").mkdir()
    (tmp_path / "industries").mkdir()
    env_file = tmp_path / "infra" / ".env"
    env_file.write_text("ERPNEXT_VERSION=v15\n", encoding="utf-8")

    import demostackkit.core.discovery as discovery

    original = discovery.get_industries_root
    discovery.get_industries_root = lambda: tmp_path / "industries"
    try:
        with pytest.raises(typer.Exit):
            use(version)
    finally:
        discovery.get_industries_root = original

    assert _read_version(env_file) == "v15"


def test_supported_versions_still_includes_bare_majors() -> None:
    assert {"v14", "v15", "v16"} <= SUPPORTED_VERSIONS


def test_write_version_round_trip(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("FOO=bar\nERPNEXT_VERSION=v15\nBAZ=qux\n", encoding="utf-8")
    _write_version(env_file, "v16.61.0")
    assert _read_version(env_file) == "v16.61.0"
    assert "FOO=bar" in env_file.read_text(encoding="utf-8")
    assert "BAZ=qux" in env_file.read_text(encoding="utf-8")
