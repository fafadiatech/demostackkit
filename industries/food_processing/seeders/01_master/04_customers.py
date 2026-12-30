"""Create food retail, distributor, hospitality and institutional customers."""
from __future__ import annotations
import csv,json
from demostackkit.seeder.base import BaseMasterSeeder
class CustomerSeeder(BaseMasterSeeder):
 label='Food Customers'
 priority=40
 def validate(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.customers
  return [] if p.exists() else [f'Customers CSV not found: {p}']
 def run(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.customers
  with open(p,newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  payload=json.dumps(rows); groups=json.dumps(sorted({r['customer_group'] for r in rows}))
  script=f\"\"\"
import json
for g in json.loads('''{groups}'''):
 if not frappe.db.exists('Customer Group',g): frappe.get_doc({'doctype':'Customer Group','customer_group_name':g,'parent_customer_group':'All Customer Groups'}).insert(ignore_permissions=True)
for r in json.loads('''{payload}'''):
 if not frappe.db.exists('Customer',r['customer_name']): frappe.get_doc({'doctype':'Customer','customer_name':r['customer_name'],'customer_group':r['customer_group'],'territory':r['territory'],'customer_type':r['customer_type']}).insert(ignore_permissions=True)
frappe.db.commit()
print('Food customers ready: '+str(len(json.loads('''{payload}'''))))
\"\"\"
  self._exec(script,timeout=180)
  self.ctx.cache_set('customer_names',[r['customer_name'] for r in rows])
