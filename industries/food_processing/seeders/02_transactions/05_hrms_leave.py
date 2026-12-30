"""Create leave types, policy, allocations and realistic leave applications."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
class HRMSLeaveSeeder(BaseTransactionSeeder):
 label='HRMS Leave Types, Allocations & Applications'
 priority=242
 _volume_attr='leave_applications'
 default_volume=28
 def run(self):
  cfg=self.ctx.industry_config; company=self.ctx.cache_get('company_name',cfg.company.name)
  start=parse_relative_date(cfg.seed.date_range.start); end=parse_relative_date(cfg.seed.date_range.end)
  payload=json.dumps({'company':company,'start':start.isoformat(),'end':end.isoformat(),'volume':self.volume})
  script=f"""
import json
from datetime import date,timedelta
p=json.loads('''{payload}''')
if not frappe.db.exists('DocType','Leave Application'):
 print('HRMS Leave unavailable; skipped'); raise SystemExit(0)
for name,days in [('Casual Leave',12),('Sick Leave',10),('Earned Leave',18),('Compensatory Off',5),('Maternity Leave',180),('Paternity Leave',15)]:
 if not frappe.db.exists('Leave Type',name): frappe.get_doc({{'doctype':'Leave Type','leave_type_name':name,'is_lwp':0,'allow_negative':0,'max_leaves_allowed':days,'is_carry_forward':1 if name=='Earned Leave' else 0}}).insert(ignore_permissions=True)
frappe.db.commit()
emps=frappe.get_all('Employee',filters={{'company':p['company'],'status':'Active'}},fields=['name','date_of_joining'])
start=date.fromisoformat(p['start']); end=date.fromisoformat(p['end']); span=max((end-start).days,1); created=0
for i in range(p['volume']):
 emp=emps[i%len(emps)]; leave_type=['Casual Leave','Sick Leave','Earned Leave','Compensatory Off'][i%4]
 from_date=start+timedelta(days=(i*11)%span)
 if from_date.weekday()==6: from_date+=timedelta(days=1)
 to_date=from_date+timedelta(days=i%2)
 try:
  d=frappe.get_doc({{'doctype':'Leave Application','employee':emp.name,'leave_type':leave_type,'from_date':from_date,'to_date':to_date,'company':p['company'],'description':'Demo leave request for workforce planning','status':'Approved','posting_date':from_date}})
  d.insert(ignore_permissions=True); d.status='Approved'; d.submit(); created+=1
 except Exception as ex: print(f'WARN leave {{{emp.name}}} {{{from_date}}}: {{{ex}}}')
frappe.db.commit(); print(f'Leave Applications: submitted={{{created}}}')
"""
  self._exec(script,timeout=600)
