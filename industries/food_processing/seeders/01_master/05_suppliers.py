"""Create produce farms, ingredient suppliers and packaging vendors."""
from __future__ import annotations
import csv,json
from demostackkit.seeder.base import BaseMasterSeeder
class SupplierSeeder(BaseMasterSeeder):
 label='Food Ingredient & Packaging Suppliers'
 priority=50
 def validate(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.suppliers
  return [] if p.exists() else [f'Suppliers CSV not found: {p}']
 def run(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.suppliers
  with open(p,newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  payload=json.dumps(rows); groups=json.dumps(sorted({r['supplier_group'] for r in rows}))
  script=f\"\"\"
import json
for g in json.loads('''{groups}'''):
 if not frappe.db.exists('Supplier Group',g): frappe.get_doc({'doctype':'Supplier Group','supplier_group_name':g,'parent_supplier_group':'All Supplier Groups'}).insert(ignore_permissions=True)
for r in json.loads('''{payload}'''):
 if not frappe.db.exists('Supplier',r['supplier_name']): frappe.get_doc({'doctype':'Supplier','supplier_name':r['supplier_name'],'supplier_group':r['supplier_group'],'country':r['country'],'supplier_type':r['supplier_type']}).insert(ignore_permissions=True)
frappe.db.commit()
\"\"\"
  self._exec(script,timeout=180)
  self.ctx.cache_set('supplier_names',[r['supplier_name'] for r in rows])
  self.ctx.cache_set('rm_supplier_names',[r['supplier_name'] for r in rows if r['supplier_group']!='Packaging Suppliers'])
  self.ctx.cache_set('traded_supplier_names',[r['supplier_name'] for r in rows if r['supplier_group']=='Packaging Suppliers'])
