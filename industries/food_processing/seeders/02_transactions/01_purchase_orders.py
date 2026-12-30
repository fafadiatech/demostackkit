"""Purchase orders for food ingredients and packaging consumables."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
class PurchaseOrderSeeder(BaseTransactionSeeder):
 label='Food Ingredient & Packaging Purchase Orders'
 priority=210
 _volume_attr='purchase_orders'
 def validate(self):
  return [f'{k} not in cache — run master seeders first' for k in ('rm_supplier_names','traded_supplier_names','rm_items') if not self.ctx.cache_get(k)]
 def run(self):
  rng=self.ctx.random; cfg=self.ctx.industry_config.seed; company=self.ctx.cache_get('company_name',self.ctx.industry_config.company.name)
  suppliers=self.ctx.cache_get('rm_supplier_names',[]); packaging=self.ctx.cache_get('traded_supplier_names',[]); items=self.ctx.cache_get('rm_items',[])
  if not suppliers or not packaging or not items:return
  start=parse_relative_date(cfg.date_range.start); end=parse_relative_date(cfg.date_range.end); span=max(1,(end-start).days); orders=[]
  for n in range(self.volume):
   dt=start+timedelta(days=rng.randint(0,span)); supplier=rng.choice(packaging if n%5==0 else suppliers); chosen=rng.sample(items,min(rng.randint(1,4),len(items)))
   lines=[{'item_code':x['item_code'],'qty':rng.randint(30,400),'rate':round(x['valuation_rate']*rng.uniform(.93,1.12),2),'uom':x['stock_uom'],'schedule_date':(dt+timedelta(days=rng.randint(3,14))).isoformat()} for x in chosen]
   orders.append({'supplier':supplier,'date':dt.isoformat(),'required':max(x['schedule_date'] for x in lines),'items':lines})
  payload=json.dumps(orders)
  script=f"""
import json
created=0
for o in json.loads('''{payload}'''):
 try:
  po=frappe.get_doc({{'doctype':'Purchase Order','company':'{company}','supplier':o['supplier'],'transaction_date':o['date'],'schedule_date':o['required'],'items':[{{'item_code':i['item_code'],'qty':i['qty'],'rate':i['rate'],'schedule_date':i['schedule_date'],'uom':i['uom'],'stock_uom':i['uom'],'conversion_factor':1}} for i in o['items']]}})
  po.insert(ignore_permissions=True); po.submit(); created+=1
 except Exception as exc: print(f"WARN food PO: {{{exc}}}")
frappe.db.commit()
print(f'Food Purchase Orders created: {{{created}}}')
"""
  self._exec(script,timeout=300)
