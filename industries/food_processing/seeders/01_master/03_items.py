"""Create ingredient, packaging and finished-food items; populate shared seeder caches."""
from __future__ import annotations
import csv,json
from demostackkit.seeder.base import BaseMasterSeeder
_FG={'Mango Juice','Tomato Ketchup','Potato Chips'}
_RM={'Fruits & Vegetables','Ingredients & Additives','Bottles & Closures','Flexible Packaging'}
class ItemSeeder(BaseMasterSeeder):
 label='Food Items (ingredients, packaging and finished goods)'
 priority=30
 def validate(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.items
  return [] if p.exists() else [f'Items CSV not found: {p}']
 def run(self):
  p=self.ctx.industry_config.industry_dir/self.ctx.industry_config.data.items
  with open(p,newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
  payload=json.dumps(rows); uoms=json.dumps(sorted({r['stock_uom'] for r in rows}))
  script=f\"\"\"
import json
for uom in json.loads('''{uoms}'''):
 if not frappe.db.exists('UOM',uom): frappe.get_doc({'doctype':'UOM','uom_name':uom}).insert(ignore_permissions=True)
for r in json.loads('''{payload}'''):
 if frappe.db.exists('Item',r['item_code']): continue
 frappe.get_doc({'doctype':'Item','item_code':r['item_code'],'item_name':r['item_name'],'item_group':r['item_group'],'stock_uom':r['stock_uom'],'description':r['description'],'is_stock_item':int(r['is_stock_item']),'is_sales_item':int(r['is_sales_item']),'is_purchase_item':int(r['is_purchase_item']),'has_batch_no':int(r['has_batch_no']),'create_new_batch':int(r['has_batch_no']),'has_expiry_date':int(r['has_expiry_date']),'valuation_rate':float(r['valuation_rate']),'standard_rate':float(r['selling_rate'] or r['valuation_rate'])}).insert(ignore_permissions=True)
frappe.db.commit()
print('Food Item master definitions processed: '+str(len(json.loads('''{payload}'''))))
\"\"\"
  self._exec(script,timeout=180)
  self.ctx.cache_set('item_codes',[r['item_code'] for r in rows])
  self.ctx.cache_set('fg_item_codes',[r['item_code'] for r in rows if r['item_group'] in _FG])
  self.ctx.cache_set('rm_item_codes',[r['item_code'] for r in rows if r['item_group'] in _RM])
  self.ctx.cache_set('rm_items',[{'item_code':r['item_code'],'stock_uom':r['stock_uom'],'valuation_rate':float(r['valuation_rate'])} for r in rows if r['item_group'] in _RM])
  self.ctx.cache_set('item_valuation_by_code',{r['item_code']:float(r['valuation_rate']) for r in rows})
