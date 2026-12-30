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


@pytest.mark.unit
def test_item_seeder_generates_valid_python_with_uom_and_item_dicts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Catch unescaped dictionary braces in the ItemSeeder f-string."""
    from types import SimpleNamespace

    industry_dir = tmp_path
    csv_path = industry_dir / "items.csv"
    csv_path.write_text(
        "item_code,item_name,item_group,stock_uom,description,is_stock_item,"
        "is_sales_item,is_purchase_item,has_batch_no,has_expiry_date,"
        "valuation_rate,selling_rate\n"
        "TEST-ITEM,Test Item,Ingredients & Additives,Kg,Test,1,1,1,1,1,10,12\n",
        encoding="utf-8",
    )
    ctx = SimpleNamespace(
        industry_config=SimpleNamespace(
            industry_dir=industry_dir,
            data=SimpleNamespace(items=Path("items.csv")),
        ),
        cache_set=lambda key, value: None,
    )

    classes = discover_seeders(ROOT / "industries" / "food_processing")
    seeder_cls = next(cls for cls in classes if cls.__name__ == "ItemSeeder")
    captured: list[str] = []
    monkeypatch.setattr(seeder_cls, "_exec", lambda self, script, timeout=120: captured.append(script))
    seeder_cls(ctx).run()

    assert len(captured) == 1
    script = captured[0]
    compile(script, "generated_items.py", "exec")
    assert "frappe.get_doc({'doctype': 'UOM', 'uom_name': uom})" in script
    assert "frappe.get_doc({'doctype': 'Item'" in script
    assert "'shelf_life_in_days': int(row.get('shelf_life_in_days') or (365 if int(row.get('has_expiry_date', 0)) else 0))" in script
    assert "frappe.db.set_single_value('Stock Settings', 'enable_serial_and_batch_no_for_item', 1)" in script


@pytest.mark.unit
def test_food_processing_fstring_scripts_escape_literal_dict_braces() -> None:
    """Prevent recurrence of runtime f-string format-specifier errors."""
    import re

    root = ROOT / "industries" / "food_processing" / "seeders"
    offenders: list[str] = []
    pattern = re.compile(r"script\s*=\s*f(?:'''|\"\"\")(.*?)(?:'''|\"\"\")", re.DOTALL)

    for path in root.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        for match in pattern.finditer(source):
            body = match.group(1)
            if re.search(r"(?<!\{)\{['\"]", body):
                offenders.append(str(path.relative_to(ROOT)))

    assert not offenders, (
        "Embedded f-string scripts contain unescaped dictionary literals: "
        + ", ".join(sorted(set(offenders)))
    )


@pytest.mark.unit
def test_employee_seeder_generates_valid_python_with_inner_exception_variable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The generated Frappe script must interpolate its own exception variable."""
    from types import SimpleNamespace

    ctx = SimpleNamespace(
        industry_config=SimpleNamespace(
            company=SimpleNamespace(name="FreshHarvest Foods Pvt Ltd", abbr="FHF")
        ),
        cache_set=lambda key, value: None,
    )
    classes = discover_seeders(ROOT / "industries" / "food_processing")
    seeder_cls = next(cls for cls in classes if cls.__name__ == "EmployeeSeeder")
    captured: list[str] = []
    monkeypatch.setattr(
        seeder_cls, "_exec", lambda self, script, timeout=120: captured.append(script)
    )

    seeder_cls(ctx).run()

    assert len(captured) == 1
    script = captured[0]
    compile(script, "generated_employees.py", "exec")
    assert "ERROR Employee {full_name}: {ex}" in script
    assert "'company_email':(first+'.'+last+'@foodprocessing.demo').lower()" in script
    assert "'prefered_contact_email':'Company Email'" in script
    assert "prefered_contact_email':(first+'.'+last+'@foodprocessing.demo')" not in script


@pytest.mark.unit
def test_food_processing_scripts_do_not_use_triple_brace_interpolation() -> None:
    """Catch inner-script variables accidentally evaluated by the outer f-string."""
    root = ROOT / "industries" / "food_processing" / "seeders"
    offenders: list[str] = []
    for path in root.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        if "{{{" in source or "}}}" in source:
            offenders.append(str(path.relative_to(ROOT)))
    assert not offenders, (
        "Nested Frappe scripts contain triple-brace expressions that can be "
        "evaluated by the outer f-string: " + ", ".join(sorted(offenders))
    )

@pytest.mark.unit
def test_employee_seeder_does_not_depend_on_optional_employment_type(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Employee seeding must work when the optional HRMS Employment Type is absent."""
    from types import SimpleNamespace

    ctx = SimpleNamespace(
        industry_config=SimpleNamespace(
            company=SimpleNamespace(name="FreshHarvest Foods Pvt Ltd", abbr="FHF")
        ),
        cache_set=lambda key, value: None,
    )
    classes = discover_seeders(ROOT / "industries" / "food_processing")
    seeder_cls = next(cls for cls in classes if cls.__name__ == "EmployeeSeeder")
    captured: list[str] = []
    monkeypatch.setattr(
        seeder_cls, "_exec", lambda self, script, timeout=120: captured.append(script)
    )

    seeder_cls(ctx).run()

    assert len(captured) == 1
    script = captured[0]
    compile(script, "generated_employees.py", "exec")
    assert "'Employment Type'" not in script
    assert "'employment_type'" not in script
    assert "'employee_type_name'" not in script


@pytest.mark.unit
def test_hrms_expense_seeder_handles_missing_employee_doctype_and_reports_empty_workforce() -> None:
    """Optional HRMS workflows must skip cleanly when Employee is not installed."""
    source = (
        ROOT / "industries" / "food_processing" / "seeders"
        / "02_transactions" / "06_hrms_expenses.py"
    ).read_text(encoding="utf-8")

    assert "frappe.db.exists('DocType','Employee')" in source
    assert "HRMS Employee DocType unavailable; employee advances and expense claims skipped" in source
    assert "no active employees exist for company" in source
    assert "Check HRMS Employee seeding output above this step." in source


@pytest.mark.unit
def test_employee_seeder_fails_with_actionable_diagnostics_when_creation_fails() -> None:
    """Do not silently continue when every Employee insert fails."""
    source = (
        ROOT / "industries" / "food_processing" / "seeders"
        / "01_master" / "11_employees.py"
    ).read_text(encoding="utf-8")

    assert "errors=[]" in source
    assert "ERROR Employee " in source
    assert "Employee seeding failed. First errors:" in source
    assert "Employee seeding produced zero employees for company" in source


@pytest.mark.unit
def test_food_processing_employee_seeder_follows_industry_employee_pattern() -> None:
    """Keep Employee creation aligned with the proven chemical-industry flow."""
    source = (
        ROOT / "industries" / "food_processing" / "seeders"
        / "01_master" / "11_employees.py"
    ).read_text(encoding="utf-8")

    assert "def resolve_department(bare):" in source
    assert "frappe.db.exists('Department',scoped)" in source
    assert "'department':resolve_department(dept)" in source
    assert "print('EMPLOYEE_IDS='+json.dumps(ids))" in source
    assert "if errors:" in source
    assert "raise SystemExit('Employee seeding failed. First errors:'" in source


@pytest.mark.unit
def test_employee_user_seeder_uses_valid_reserved_email_domain() -> None:
    """Demo login addresses must pass Frappe email validation."""
    source = (
        ROOT / "demostackkit" / "seeders" / "01_master" / "84_employee_users.py"
    ).read_text(encoding="utf-8")

    assert '"domain": f"{self.ctx.industry_slug.replace(\'_\', \'-\')}.example.com"' in source
    assert '"domain": f"{self.ctx.industry_slug}.example.com"' not in source
    assert '"domain": f"{self.ctx.industry_slug}.demo"' not in source
    assert "candidate = local + '@' + payload['domain']" in source
