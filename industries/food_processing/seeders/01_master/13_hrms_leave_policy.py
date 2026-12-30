"""Configure leave policy and annual leave allocations for active employees."""
from __future__ import annotations
from demostackkit.seeder.base import BaseMasterSeeder
class HRMSLeavePolicySeeder(BaseMasterSeeder):
 label='HRMS Leave Policy & Allocations'
 priority=83
 def run(self):
  company=self.ctx.cache_get('company_name',self.ctx.industry_config.company.name)
  script=f"""
company='{company}'
if not frappe.db.exists('DocType','Leave Policy'):
 print('Leave Policy doctype unavailable; skipped'); raise SystemExit(0)
policy_name='FreshHarvest Annual Leave Policy'
if not frappe.db.exists('Leave Policy',policy_name):
 try:
  policy=frappe.get_doc({{'doctype':'Leave Policy','leave_policy':policy_name,'company':company,'leave_policy_details':[{{'leave_type':'Casual Leave','annual_allocation':12}},{{'leave_type':'Sick Leave','annual_allocation':10}},{{'leave_type':'Earned Leave','annual_allocation':18}}]}})
  policy.insert(ignore_permissions=True); policy.submit()
 except Exception as ex: print(f'WARN Leave Policy: {{{ex}}}')
emps=frappe.get_all('Employee',filters={{'company':company,'status':'Active'}},fields=['name','date_of_joining'])
from frappe.utils import getdate, get_first_day, get_last_day, nowdate
start=get_first_day(nowdate()); end=get_last_day(nowdate()); made=0
for emp in emps:
 for leave_type,days in [('Casual Leave',12),('Sick Leave',10),('Earned Leave',18)]:
  if frappe.db.exists('Leave Allocation',{{'employee':emp.name,'leave_type':leave_type,'from_date':start,'to_date':end,'docstatus':1}}): continue
  try:
   d=frappe.get_doc({{'doctype':'Leave Allocation','employee':emp.name,'company':company,'leave_type':leave_type,'from_date':start,'to_date':end,'new_leaves_allocated':days}})
   d.insert(ignore_permissions=True); d.submit(); made+=1
  except Exception as ex: print(f'WARN leave allocation {{{emp.name}}} {{{leave_type}}}: {{{ex}}}')
frappe.db.commit(); print(f'Leave allocations submitted={{{made}}}')
"""
  self._exec(script,timeout=600)
