"""Create employee advances and expense claims for operational HR/finance workflows."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
class HRMSExpenseSeeder(BaseTransactionSeeder):
 label='HRMS Employee Advances & Expense Claims'
 priority=244
 _volume_attr='expense_claims'
 default_volume=18
 def run(self):
  cfg=self.ctx.industry_config; company=self.ctx.cache_get('company_name',cfg.company.name); start=parse_relative_date(cfg.seed.date_range.start)
  payload=json.dumps({'company':company,'start':start.isoformat(),'volume':self.volume})
  script=f"""
import json
from datetime import date,timedelta
p=json.loads('''{payload}''')
if not frappe.db.exists('DocType','Employee'):
 print('HRMS Employee DocType unavailable; employee advances and expense claims skipped')
 raise SystemExit(0)
emps=frappe.get_all('Employee',filters={{'company':p['company'],'status':'Active'}},fields=['name'])
if not emps:
 raise SystemExit('HRMS Employee DocType is installed, but no active employees exist for company '+p['company']+'. Check HRMS Employee seeding output above this step.')
created_adv=created_claim=0
for i in range(max(3,p['volume']//4)):
 emp=emps[(i*3)%len(emps)]; dt=date.fromisoformat(p['start'])+timedelta(days=i*9)
 try:
  adv=frappe.get_doc({{'doctype':'Employee Advance','employee':emp.name,'company':p['company'],'purpose':'Local procurement / business travel','advance_amount':2500+(i%5)*500,'posting_date':dt}})
  adv.insert(ignore_permissions=True); adv.submit(); created_adv+=1
 except Exception as ex: print(f'WARN advance {{emp.name}}: {{ex}}')
for i in range(p['volume']):
 emp=emps[(i*5)%len(emps)]; dt=date.fromisoformat(p['start'])+timedelta(days=i*4)
 try:
  claim=frappe.get_doc({{'doctype':'Expense Claim','employee':emp.name,'company':p['company'],'posting_date':dt,'expenses':[{{'expense_date':dt,'expense_type':'Travel','description':'Customer visit, supplier audit or plant operations','amount':1200+(i%6)*375}}]}})
  claim.insert(ignore_permissions=True); claim.submit(); created_claim+=1
 except Exception as ex: print(f'WARN expense claim {{emp.name}}: {{ex}}')
frappe.db.commit(); print(f'Employee Advances={{created_adv}}, Expense Claims={{created_claim}}')
"""
  self._exec(script,timeout=600)
