"""Best-effort, schema-driven demo coverage for every installed HRMS DocType.

This is intentionally a final pass after the industry-specific HR seeders: it
uses real Frappe metadata and existing linked records, never invents Link names.
Unsupported/system/child DocTypes are reported with a reason instead of being
silently treated as seeded.
"""
from __future__ import annotations

import json
from demostackkit.seeder.base import BaseTransactionSeeder


class HRMSDocTypeCoverageSeeder(BaseTransactionSeeder):
    label = "HRMS Dynamic DocType Coverage"
    priority = 299
    required = False
    _volume_attr = "hrms_doctype_records"
    default_volume = 1

    def run(self) -> None:
        company = self.ctx.cache_get("company_name", self.ctx.industry_config.company.name)
        payload = json.dumps({"company": company, "records_per_doctype": max(1, self.volume)})
        script = f"""
import json
from datetime import date, datetime, timedelta
from decimal import Decimal
p = json.loads('''{payload}''')

# Resolve the modules actually provided by the installed HRMS app. This keeps
# the discovery dynamic across HRMS v16 patch releases and optional modules.
hrms_modules = set()
for row in frappe.get_all("Module Def", filters={{"app_name": "hrms"}}, fields=["module_name"]):
    if row.module_name:
        hrms_modules.add(row.module_name)

if not hrms_modules:
    print("HRMS DocType coverage: HRMS app/modules not installed; skipped")
    raise SystemExit(0)

meta_rows = frappe.get_all(
    "DocType",
    filters={{"module": ["in", sorted(hrms_modules)], "issingle": 0, "istable": 0}},
    fields=["name", "module", "custom", "is_virtual"],
    order_by="module asc, name asc",
)
# Never seed framework metadata, child rows, virtual models or custom
# configuration DocTypes as ordinary business records.
excluded = {{
    "DocType", "DocField", "DocPerm", "DocType Link", "Module Def",
    "Patch Log", "Installed Applications", "Version",
}}
skip_modules = {{"Desk", "Core", "Email", "Website"}}

def existing_link(doctype):
    try:
        rows = frappe.get_all(doctype, pluck="name", limit=1)
        return rows[0] if rows else None
    except Exception:
        return None

def make_value(field, idx):
    ft, fname, opts = field.fieldtype, field.fieldname, field.options
    if field.default not in (None, ""):
        return None
    if ft == "Check": return 1
    if ft in ("Int", "Long Int"): return 1
    if ft in ("Float", "Currency", "Percent"): return 100.0
    if ft == "Date": return date.today().isoformat()
    if ft == "Datetime": return datetime.now().replace(microsecond=0).isoformat(sep=" ")
    if ft == "Time": return "09:00:00"
    if ft == "Select":
        values = [x.strip() for x in (opts or "").splitlines() if x.strip()]
        return values[0] if values else None
    if ft == "Link":
        return existing_link(opts) if opts else None
    if ft == "Dynamic Link":
        return None
    if ft in ("Data", "Small Text", "Text", "Long Text", "Code", "Read Only"):
        if fname in ("company",): return p["company"]
        if fname in ("title", "subject", "employee_name"): return "FreshHarvest HR demo " + str(idx)
        if fname in ("description", "remarks", "reason", "purpose", "notes"):
            return "Demonstration record for FreshHarvest Foods HR operations."
        if fname in ("first_name",): return "Demo"
        if fname in ("last_name",): return "Employee"
        if fname in ("email", "personal_email", "company_email"):
            return "hr.demo" + str(idx) + "@foodprocessing.demo"
        return "FreshHarvest HR demo " + str(idx)
    if ft == "Attach": return None
    if ft in ("Attach Image", "Signature", "Barcode", "Geolocation", "Password", "HTML", "HTML Editor", "Heading", "Section Break", "Column Break", "Tab Break", "Button", "Fold", "Image"):
        return None
    return None

created, existing, skipped, failed = [], [], [], []
for row in meta_rows:
    dt = row.name
    if dt in excluded or row.module in skip_modules or row.custom or row.is_virtual:
        skipped.append((dt, "system/custom/virtual DocType"))
        continue
    meta = frappe.get_meta(dt)
    if meta.issingle or meta.istable:
        skipped.append((dt, "single/child DocType"))
        continue
    count_before = frappe.db.count(dt)
    if count_before:
        existing.append((dt, count_before))
        continue

    # One meaningful record per empty DocType. Link fields are populated only
    # from existing documents, so no dangling or fabricated references occur.
    made = 0
    last_error = None
    for idx in range(1, p["records_per_doctype"] + 1):
        values = {{"doctype": dt}}
        blocked = []
        for field in meta.fields:
            if not field.fieldname or field.fieldtype in ("Section Break", "Column Break", "Tab Break", "HTML", "HTML Editor", "Button", "Fold", "Image"):
                continue
            if field.fieldname in ("name", "owner", "creation", "modified", "modified_by", "docstatus", "idx"):
                continue
            if field.fieldtype == "Table":
                # Child tables need their own required child-field payload.
                # Leave optional tables empty; required child tables are reported.
                if field.reqd:
                    blocked.append("required child table " + field.fieldname)
                continue
            if not field.reqd and field.fieldname not in ("company",):
                continue
            value = make_value(field, idx)
            if value is None:
                if field.reqd:
                    blocked.append("unresolved required field " + field.fieldname + " (" + field.fieldtype + ")")
                continue
            values[field.fieldname] = value
        if blocked:
            last_error = "; ".join(blocked)
            break
        try:
            doc = frappe.get_doc(values)
            doc.insert(ignore_permissions=True)
            made += 1
        except Exception as exc:
            last_error = str(exc).splitlines()[0][:240]
            frappe.db.rollback()
            break
    if made:
        created.append((dt, made))
        frappe.db.commit()
    else:
        failed.append((dt, last_error or "no compatible mandatory fields"))

print("\\nHRMS DOCTYPE COVERAGE REPORT")
print("Modules discovered: " + ", ".join(sorted(hrms_modules)))
print("DocTypes discovered: " + str(len(meta_rows)))
print("Already populated: " + str(len(existing)))
print("Newly populated: " + str(len(created)))
print("Skipped by design: " + str(len(skipped)))
print("Needs specialised seeder / failed: " + str(len(failed)))
for dt, n in created: print("CREATED " + dt + ": " + str(n))
for dt, n in existing: print("EXISTS  " + dt + ": " + str(n))
for dt, reason in skipped: print("SKIPPED " + dt + ": " + reason)
for dt, reason in failed: print("REVIEW  " + dt + ": " + str(reason))
frappe.db.commit()
"""
        report = self._exec(script, timeout=900)
        if report.strip():
            print(report.strip())
