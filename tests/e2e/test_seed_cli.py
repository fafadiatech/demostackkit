"""End-to-end tests for the public DemoStackKit seeding CLI.

These tests exercise the installed demostackkit command rather than calling
SeedRunner directly. They require an existing ERPNext site and healthy
backend container. Opt in with DSK_E2E=1 after running demostackkit up.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from demostackkit.core.config import load_industry_config
from demostackkit.core.discovery import get_industries_root
from demostackkit.erpnext.bench import BenchClient

REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_CONTAINER = os.getenv("DSK_E2E_BACKEND_CONTAINER", "demostackkit-backend-1")
INDUSTRY = os.getenv("DSK_E2E_INDUSTRY", "garment")
ENABLED = os.getenv("DSK_E2E", "").lower() in {"1", "true", "yes"}


def _backend_is_healthy() -> bool:
    if not shutil.which("docker"):
        return False
    result = subprocess.run(
        ["docker", "inspect", "--format={{.State.Health.Status}}", BACKEND_CONTAINER],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    return result.returncode == 0 and result.stdout.strip() == "healthy"


pytestmark = [
    pytest.mark.e2e,
    pytest.mark.skipif(not ENABLED, reason="set DSK_E2E=1 to run against a live ERPNext site"),
    pytest.mark.skipif(not _backend_is_healthy(), reason="ERPNext backend container is not healthy"),
]


def _config() -> Any:
    industry_dir = get_industries_root() / INDUSTRY
    if not industry_dir.is_dir():
        pytest.fail(f"Configured E2E industry does not exist: {INDUSTRY}")
    return load_industry_config(industry_dir / "industry.yaml")


def _run_seed_command(phase: str = "all") -> subprocess.CompletedProcess[str]:
    """Run the same command a DemoStackKit user runs and retain its output."""
    executable = shutil.which("demostackkit")
    command = (
        [executable, "seed", INDUSTRY, "--phase", phase, "--verbose"]
        if executable
        else [sys.executable, "-m", "demostackkit", "seed", INDUSTRY, "--phase", phase, "--verbose"]
    )
    return subprocess.run(
        command,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        timeout=int(os.getenv("DSK_E2E_SEED_TIMEOUT", "1800")),
        check=False,
    )


def _doc_count(bench: BenchClient, doctype: str) -> int:
    result = bench.execute(f"frappe.db.count({doctype!r})")
    return int(result)


@pytest.mark.e2e
def test_seed_cli_creates_erpnext_data_and_is_idempotent() -> None:
    """Seed all phases through the CLI, verify ERPNext rows, then rerun.

    The count snapshot catches a successful CLI exit that silently created no
    data. The second run verifies that the standard seed command is safe to
    repeat without multiplying core records.
    """
    config = _config()
    bench = BenchClient(container=BACKEND_CONTAINER, site=config.site.name)

    before = {
        doctype: _doc_count(bench, doctype)
        for doctype in ("Item", "Customer", "Supplier", "Sales Order", "Purchase Order")
    }

    first = _run_seed_command("all")
    assert first.returncode == 0, (
        "demostackkit seed command failed.\n"
        f"STDOUT:\n{first.stdout[-12000:]}\nSTDERR:\n{first.stderr[-12000:]}"
    )

    after_first = {doctype: _doc_count(bench, doctype) for doctype in before}
    assert after_first["Item"] > 0, f"No Items were seeded: {after_first}"
    assert after_first["Customer"] > 0, f"No Customers were seeded: {after_first}"
    assert after_first["Supplier"] > 0, f"No Suppliers were seeded: {after_first}"

    second = _run_seed_command("all")
    assert second.returncode == 0, (
        "Second demostackkit seed run failed (idempotency check).\n"
        f"STDOUT:\n{second.stdout[-12000:]}\nSTDERR:\n{second.stderr[-12000:]}"
    )

    after_second = {doctype: _doc_count(bench, doctype) for doctype in before}
    assert after_second == after_first, (
        "Repeated seeding changed core DocType counts; expected idempotent results.\n"
        f"Before: {before}\nAfter first run: {after_first}\n"
        f"After second run: {after_second}"
    )
