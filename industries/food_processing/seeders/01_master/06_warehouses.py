"""Create food-grade stores for ingredients, packaging, WIP, finished foods and dispatch."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
class WarehouseSeeder(BaseMasterSeeder):
 label='Food Warehouses'
 priority=60
 def run(self):
  company=self.ctx.cache_get('company_name',self.ctx.industry_config.company.name); abbr=self.ctx.cache_get('company_abbr',self.ctx.industry_config.company.abbr)
  rows=[('Raw Material Store',f'All Warehouses - {abbr}'),('Packaging Store',f'All Warehouses - {abbr}'),('Work In Progress',f'All Warehouses - {abbr}'),('Finished Goods Store',f'All Warehouses - {abbr}'),('Quality Hold',f'All Warehouses - {abbr}'),('Cold Dispatch Area',f'All Warehouses - {abbr}')]
  payload=json.dumps(rows)
  script=f\"\"\"
import json
for name,parent in json.loads('''{payload}'''):
 full=name+' - {abbr}'
 if not frappe.db.exists('Warehouse',full): frappe.get_doc({'doctype':'Warehouse','warehouse_name':name,'parent_warehouse':parent,'company':'{company}'}).insert(ignore_permissions=True)
frappe.db.commit()
\"\"\"
  self._exec(script)
