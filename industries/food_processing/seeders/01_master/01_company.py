"""Create FreshHarvest Foods and required warehouse types."""
from __future__ import annotations

from demostackkit.seeder.base import BaseMasterSeeder


class CompanySeeder(BaseMasterSeeder):
    label = "Company"
    priority = 10

    def run(self) -> None:
        company = self.ctx.industry_config.company
        script = f"""
for wh_type in ["Transit", "Finished Goods", "Work In Progress", "Stores"]:
    if not frappe.db.exists("Warehouse Type", wh_type):
        frappe.get_doc({{
            "doctype": "Warehouse Type",
            "name": wh_type,
            "warehouse_type": wh_type,
        }}).insert(ignore_permissions=True)

if not frappe.db.exists("Company", "{company.name}"):
    frappe.get_doc({{
        "doctype": "Company",
        "company_name": "{company.name}",
        "abbr": "{company.abbr}",
        "default_currency": "{company.currency}",
        "country": "{company.country}",
        "create_chart_of_accounts_based_on": "Standard Template",
        "chart_of_accounts": "Standard",
    }}).insert(ignore_permissions=True)

frappe.db.commit()
print("Company ready: {company.name}")
"""
        self._exec(script)
        self.ctx.cache_set("company_name", company.name)
        self.ctx.cache_set("company_abbr", company.abbr)
        self.ctx.cache_set("currency", company.currency)
