"""Seed HRMS appraisals, training programmes/events, job openings and applicants."""
from __future__ import annotations
import json
from datetime import timedelta
from demostackkit.seeder.base import BaseTransactionSeeder
from demostackkit.seeder.utils import parse_relative_date
class HRMSDevelopmentSeeder(BaseTransactionSeeder):
 label='HRMS Recruitment, Training & Performance'
 priority=246
 _volume_attr='hr_development_records'
 default_volume=20
 def run(self):
  cfg=self.ctx.industry_config; company=self.ctx.cache_get('company_name',cfg.company.name); start=parse_relative_date(cfg.seed.date_range.start)
  payload=json.dumps({'company':company,'start':start.isoformat(),'volume':self.volume})
  script=f"""
import json
from datetime import date,timedelta
p=json.loads('''{payload}''')
if not frappe.db.exists('DocType','Training Program'):
 print('HRMS training/recruitment doctypes unavailable; skipped'); raise SystemExit(0)
for title in ['Food Safety & GMP','HACCP Refresher','Machine Safety & Lockout','Cold Chain Handling','Leadership for Shift Supervisors']:
 if not frappe.db.exists('Training Program',title):
  try: frappe.get_doc({{'doctype':'Training Program','training_program':title,'description':'FreshHarvest Foods workforce capability programme'}}).insert(ignore_permissions=True)
  except Exception as ex: print(f'WARN Training Program {{{title}}}: {{{ex}}}')
emps=frappe.get_all('Employee',filters={{'company':p['company'],'status':'Active'}},fields=['name','employee_name','department'])
created=0
for i in range(min(p['volume'],len(emps))):
 emp=emps[i]; title=['Food Safety & GMP','HACCP Refresher','Machine Safety & Lockout','Cold Chain Handling','Leadership for Shift Supervisors'][i%5]
 dt=date.fromisoformat(p['start'])+timedelta(days=i*3)
 try:
  event=frappe.get_doc({{'doctype':'Training Event','event_name':title+' - '+str(dt),'training_program':title,'start_time':str(dt)+' 09:00:00','end_time':str(dt)+' 16:00:00','employees':[{{'employee':emp.name}}]}})
  event.insert(ignore_permissions=True); created+=1
 except Exception as ex: print(f'WARN Training Event {{{title}}}: {{{ex}}}')
for title,department in [('Food Safety Officer','Quality & Food Safety'),('Production Shift Supervisor','Production'),('Cold Chain Coordinator','Procurement & Supply Chain')]:
 if not frappe.db.exists('Job Opening',{{'designation':title,'status':'Open'}}):
  try: frappe.get_doc({{'doctype':'Job Opening','job_title':title,'designation':title,'status':'Open','company':p['company'],'description':'Demo recruitment pipeline for FreshHarvest Foods.'}}).insert(ignore_permissions=True)
  except Exception as ex: print(f'WARN Job Opening {{{title}}}: {{{ex}}}')
frappe.db.commit(); print(f'Training Events created={{{created}}}; job openings processed')
"""
  self._exec(script,timeout=600)
