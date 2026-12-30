"""Outgoing quality inspections for food products using food-safety specifications."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
PARAMS=[('Brix (°Bx)',11,16),('pH',3.2,4.5),('Net Weight (g)',95,105),('Moisture (%)',1,5),('Seal Integrity (0/1)',1,1)]
class QualityInspectionSeeder(BaseTransactionSeeder):
 label='Food Quality Inspections'
 priority=230
 _volume_attr='quality_inspections'
 default_volume=18
 def validate(self):return [] if self.ctx.cache_get('fg_item_codes') else ['fg_item_codes not in cache — run ItemSeeder first']
 def run(self):
  rng=self.ctx.random; products=self.ctx.cache_get('fg_item_codes',[]); company=self.ctx.cache_get('company_name',self.ctx.industry_config.company.name)
  if not products:return
  cfg=self.ctx.industry_config.seed; start=parse_relative_date(cfg.date_range.start); end=parse_relative_date(cfg.date_range.end); span=max(1,(end-start).days); records=[]
  for _ in range(self.volume):
   accepted=rng.random()<.9; readings=[]
   for spec,lo,hi in rng.sample(PARAMS,3):
    val=round(rng.uniform(lo,hi) if accepted else rng.uniform(hi*1.01,hi*1.08),2)
    readings.append({'specification':spec,'value_type':'Numeric','min_value':lo,'max_value':hi,'reading_1':str(val),'status':'Accepted' if accepted else 'Rejected'})
   records.append({'item_code':rng.choice(products),'date':(start+timedelta(days=rng.randint(0,span))).isoformat(),'status':'Accepted' if accepted else 'Rejected','readings':readings})
  payload=json.dumps(records)
  script=f\"\"\"
import json
created=0
for r in json.loads('''{payload}'''):
 try:
  qi=frappe.get_doc({'doctype':'Quality Inspection','company':'{company}','inspection_type':'Outgoing','item_code':r['item_code'],'sample_size':5,'report_date':r['date'],'status':r['status'],'inspected_by':'Administrator','readings':r['readings']})
  qi.flags.ignore_mandatory=True; qi.insert(ignore_permissions=True); qi.submit(); created+=1
 except Exception as exc: print(f\"WARN food QC: {{exc}}\")
frappe.db.commit()
print(f'Food Quality Inspections created: {{created}}')
\"\"\"
  self._exec(script,timeout=300)
