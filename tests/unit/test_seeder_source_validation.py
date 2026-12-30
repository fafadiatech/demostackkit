"""Regression tests for seeder source syntax and generated scripts."""

from pathlib import Path

import pytest

from demostackkit.seeder.loader import discover_seeders


ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.unit
def test_all_industry_and_shared_seeders_compile() -> None:
    """Catch syntax errors in dynamically loaded seeder modules."""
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
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except (OSError, SyntaxError, UnicodeDecodeError) as exc:
            failures.append(f"{path}: {exc}")

    assert not failures, "Seeder syntax validation failed:\n" + "\n".join(failures)


@pytest.mark.unit
def test_loader_reports_invalid_seeder_source_path(tmp_path: Path) -> None:
    """A malformed module should fail with the offending file path."""
    phase_dir = tmp_path / "fixture_industry" / "seeders" / "01_master"
    phase_dir.mkdir(parents=True)
    (phase_dir / "01_broken.py").write_text('script = f"""\\n', encoding="utf-8")

    with pytest.raises(ImportError, match="01_broken.py") as exc_info:
        discover_seeders(tmp_path / "fixture_industry")

    assert isinstance(exc_info.value.__cause__, SyntaxError)


@pytest.mark.unit
def test_item_group_seeder_generates_valid_python_and_group_parents(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Catch f-string brace regressions and invalid Item Group parent setup."""
    industry_dir = ROOT / "industries" / "food_processing"
    classes = discover_seeders(industry_dir)
    seeder_cls = next(cls for cls in classes if cls.__name__ == "ItemGroupSeeder")

    captured: list[str] = []
    monkeypatch.setattr(seeder_cls, "_exec", lambda self, script: captured.append(script))
    seeder = object.__new__(seeder_cls)
    seeder.run()

    assert len(captured) == 1
    script = captured[0]
    compile(script, "generated_item_groups.py", "exec")

    assert 'frappe.get_doc({"doctype": "Item Group"' in script
    assert '"is_group": 1' in script
    assert 'parent_names = ["Raw Materials", "Packaging Materials", "Finished Foods"]' in script
    assert script.index('"is_group", 1') < script.index('for name, parent in json.loads')
    assert "Invalid format specifier" not in script
