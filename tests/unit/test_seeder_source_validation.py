"""Regression tests for seeder source syntax and loader diagnostics."""

from pathlib import Path

import pytest

from demostackkit.seeder.loader import discover_seeders


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.unit
def test_all_industry_and_shared_seeders_compile() -> None:
    """Catch syntax errors in dynamically loaded seeders before runtime."""
    roots = [ROOT / "industries", ROOT / "demostackkit" / "seeders"]
    files = sorted(
        path
        for root in roots
        if root.exists()
        for path in root.rglob("*.py")
        if not path.name.startswith("_")
    )

    assert files, "Expected to find seeder source files"

    failures: list[str] = []
    for path in files:
        try:
            source = path.read_text(encoding="utf-8")
            compile(source, str(path), "exec")
        except (OSError, SyntaxError, UnicodeDecodeError) as exc:
            failures.append(f"{path}: {exc}")

    assert not failures, "Seeder syntax validation failed:\n" + "\n".join(failures)


@pytest.mark.unit
def test_loader_reports_invalid_seeder_source_path(tmp_path: Path) -> None:
    """A malformed module should fail with the offending file path."""
    industry_dir = tmp_path / "fixture_industry"
    phase_dir = industry_dir / "seeders" / "01_master"
    phase_dir.mkdir(parents=True)
    bad_file = phase_dir / "01_broken.py"
    bad_file.write_text('script = f\\\\"\\\\"\\\\"\n', encoding="utf-8")

    with pytest.raises(ImportError, match="01_broken.py") as exc_info:
        discover_seeders(industry_dir)

    assert isinstance(exc_info.value.__cause__, SyntaxError)
