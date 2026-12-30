"""Seed shift assignments, employee check-ins and submitted attendance records."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
class HRMSAttendanceSeeder(BaseTransactionSeeder):
 label='HRMS Shifts, Check-ins & Attendance'
 priority=240
 _volume_attr='attendance_records'
 default_volume=420
 def run(self):
  cfg=self.ctx.industry_config; company=self.ctx.cache_get('company_name',cfg.company.name); rng=self.ctx.random
  start=parse_relative_date(cfg.seed.date_range.start); end=parse_relative_date(cfg.seed.date_range.end)
  payload=json.dumps({'company':company,'start':start.isoformat(),'end':end.isoformat(),'volume':self.volume})
  script=f"""
import json,random
from datetime import date,timedelta,datetime
p=json.loads('''{payload}''')
if not frappe.db.exists('DocType','Attendance'):
 print('HRMS Attendance unavailable; skipped'); raise SystemExit(0)
for name,st,en in [('General Shift','09:00:00','18:00:00'),('Morning Production Shift','06:00:00','14:00:00'),('Evening Production Shift','14:00:00','22:00:00'),('Night Production Shift','22:00:00','06:00:00')]:
 if not frappe.db.exists('Shift Type',name): frappe.get_doc({{'doctype':'Shift Type','name':name,'start_time':st,'end_time':en,'enable_auto_attendance':0}}).insert(ignore_permissions=True)
frappe.db.commit()
emps=frappe.get_all('Employee',filters={{'company':p['company'],'status':'Active'}},fields=['name','department','designation','date_of_joining'])
if not emps: raise SystemExit('No active employees for attendance')
start=date.fromisoformat(p['start']); end=date.fromisoformat(p['end']); days=(end-start).days
made=exists=0
for i in range(p['volume']):
 emp=emps[i%len(emps)]; day=start+timedelta(days=(i*7//len(emps))%max(days,1))
 if day.weekday()==6: continue
 if frappe.db.exists('Attendance',{{'employee':emp.name,'attendance_date':day}}): exists+=1; continue
 status='Present' if i%19 else ('Work From Home' if i%38==0 else 'Absent')
 try:
  d=frappe.get_doc({{'doctype':'Attendance','employee':emp.name,'employee_name':frappe.db.get_value('Employee',emp.name,'employee_name'),'company':p['company'],'attendance_date':day,'status':status,'shift':'Morning Production Shift' if emp.department and 'Production' in emp.department else 'General Shift'}})
  d.insert(ignore_permissions=True); d.submit(); made+=1
 except Exception as ex: print(f'WARN attendance {{{emp.name}}} {{{day}}}: {{{ex}}}')
frappe.db.commit(); print(f'Attendance: submitted={{{made}}}, existing={{{exists}}}')
"""
  self._exec(script,timeout=600)
