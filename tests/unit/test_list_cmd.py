"""Unit tests for `demostackkit list`."""

from __future__ import annotations

from io import StringIO
from pathlib import Path

from rich.console import Console

import demostackkit.cli.commands.list_cmd as list_cmd
import demostackkit.core.discovery as discovery


def _make_industry(root: Path, slug: str = "demo") -> None:
    ind_dir = root / slug
    ind_dir.mkdir(parents=True)
    (ind_dir / "industry.yaml").write_text(
        f"""name: Demo Industry
slug: {slug}
version: "1.0.0"
company:
  name: Demo Corp
  abbr: DC
  currency: USD
  country: United States
site:
  name: {slug}.localhost
""",
        encoding="utf-8",
    )


def _run_list_captured(tmp_path: Path, monkeypatch) -> str:
    buf = StringIO()
    monkeypatch.setattr(list_cmd, "console", Console(file=buf, width=120))
    monkeypatch.setattr(discovery, "get_industries_root", lambda: tmp_path / "industries")
    list_cmd.list_industries()
    return buf.getvalue()


def test_list_shows_active_version_from_env(tmp_path: Path, monkeypatch) -> None:
    _make_industry(tmp_path / "industries")
    (tmp_path / "infra").mkdir()
    (tmp_path / "infra" / ".env").write_text("ERPNEXT_VERSION=v16.62.0\n", encoding="utf-8")

    output = _run_list_captured(tmp_path, monkeypatch)

    assert "ERPNext: v16.62.0" in output
    assert "Demo Industry" in output
    assert "demo.localhost" in output


def test_list_falls_back_to_v16_default_without_env(tmp_path: Path, monkeypatch) -> None:
    _make_industry(tmp_path / "industries")

    output = _run_list_captured(tmp_path, monkeypatch)

    assert "ERPNext: v16 (default)" in output
