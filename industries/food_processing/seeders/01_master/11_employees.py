"""Create a realistic multi-department food manufacturing workforce."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
DEPARTMENTS={
'Executive & Administration':['Managing Director','HR & Admin Manager','Executive Assistant'],
'Production':['Production Manager','Shift Supervisor','Juice Line Operator','Ketchup Line Operator','Frying Line Operator','Packaging Operator','Sanitation Operator'],
'Quality & Food Safety':['Quality Assurance Manager','Microbiologist','Food Safety Officer','QC Technician'],
'Procurement & Supply Chain':['Procurement Manager','Buyer','Warehouse Executive','Cold Chain Coordinator'],
'Sales & Marketing':['Sales Manager','Key Account Executive','Territory Sales Executive'],
'Finance & Accounts':['Finance Manager','Accountant','Accounts Executive'],
'Maintenance':['Maintenance Manager','Electrical Technician','Mechanical Technician']}
PEOPLE=[
('Ananya','Rao','Female','Managing Director','Executive & Administration','1982-03-12','2016-04-04'),('Rohit','Kulkarni','Male','HR & Admin Manager','Executive & Administration','1987-07-22','2018-06-11'),('Divya','Nair','Female','Executive Assistant','Executive & Administration','1993-11-02','2022-01-10'),
('Suresh','Hegde','Male','Production Manager','Production','1981-05-16','2017-02-13'),('Manoj','Patil','Male','Shift Supervisor','Production','1988-08-09','2019-07-01'),('Kavya','Shetty','Female','Juice Line Operator','Production','1996-02-18','2021-08-16'),('Imran','Khan','Male','Ketchup Line Operator','Production','1992-09-24','2020-04-06'),('Ramesh','Gowda','Male','Frying Line Operator','Production','1990-12-03','2019-11-18'),('Pooja','Verma','Female','Packaging Operator','Production','1995-06-14','2022-05-09'),('Sunil','Das','Male','Sanitation Operator','Production','1994-01-27','2021-03-15'),
('Meera','Iyer','Female','Quality Assurance Manager','Quality & Food Safety','1985-04-21','2018-09-03'),('Nikhil','Bhat','Male','Microbiologist','Quality & Food Safety','1991-10-05','2020-10-12'),('Farah','Shaikh','Female','Food Safety Officer','Quality & Food Safety','1990-05-30','2019-04-08'),('Sneha','Reddy','Female','QC Technician','Quality & Food Safety','1997-07-19','2023-02-20'),
('Arvind','Menon','Male','Procurement Manager','Procurement & Supply Chain','1984-06-08','2017-10-16'),('Neha','Jain','Female','Buyer','Procurement & Supply Chain','1993-12-14','2021-06-07'),('Prakash','Naik','Male','Warehouse Executive','Procurement & Supply Chain','1989-03-25','2019-02-04'),('Joseph','Mathew','Male','Cold Chain Coordinator','Procurement & Supply Chain','1992-08-11','2020-08-17'),
('Priya','Sharma','Female','Sales Manager','Sales & Marketing','1986-01-09','2017-05-15'),('Kiran','Desai','Male','Key Account Executive','Sales & Marketing','1991-04-29','2020-01-13'),('Ayesha','Khan','Female','Territory Sales Executive','Sales & Marketing','1995-09-06','2022-09-19'),
('Vikram','Joshi','Male','Finance Manager','Finance & Accounts','1983-11-17','2016-12-05'),('Lakshmi','Rao','Female','Accountant','Finance & Accounts','1990-02-07','2019-08-12'),('Amit','Paul','Male','Accounts Executive','Finance & Accounts','1994-10-23','2021-11-01'),
('Ganesh','Murthy','Male','Maintenance Manager','Maintenance','1982-07-02','2018-03-19'),('Deepak','Yadav','Male','Electrical Technician','Maintenance','1992-01-15','2020-07-06'),('Sana','Begum','Female','Mechanical Technician','Maintenance','1996-04-03','2022-11-14')]
class EmployeeSeeder(BaseMasterSeeder):
 label='HRMS Employees & Organisation'
 priority=80
 def run(self):
  cfg=self.ctx.industry_config; company=cfg.company.name; abbr=cfg.company.abbr
  payload=json.dumps({'departments':DEPARTMENTS,'people':PEOPLE})
  script=f"""
import json
p=json.loads('''{payload}'''); company='{company}'; abbr='{abbr}'
if not frappe.db.exists('DocType','Employee'):
 print('HRMS not installed; employee seed skipped'); raise SystemExit(0)
root='All Departments - '+abbr
if not frappe.db.exists('Department',root):
 frappe.get_doc({{'doctype':'Department','department_name':'All Departments','company':company,'is_group':1}}).insert(ignore_permissions=True)
for dept,designations in p['departments'].items():
 name=dept+' - '+abbr
 if not frappe.db.exists('Department',name): frappe.get_doc({{'doctype':'Department','department_name':dept,'company':company,'parent_department':root}}).insert(ignore_permissions=True)
 for title in designations:
  if not frappe.db.exists('Designation',title): frappe.get_doc({{'doctype':'Designation','designation_name':title}}).insert(ignore_permissions=True)
# Employment Type is provided by the optional HRMS app, not Frappe core.
# In HRMS v16 its autoname field is employee_type_name (not employment_type).
# Some demo stacks install ERPNext without HRMS; do not make Employee creation
# fail because this optional linked DocType is unavailable or has stale metadata.
employment_type_available = (
    'hrms' in frappe.get_installed_apps()
    and frappe.db.exists('DocType', 'Employment Type')
)
if employment_type_available:
 for title in ['Full-time','Part-time','Contract','Internship']:
  if not frappe.db.exists('Employment Type',title):
   frappe.get_doc({{'doctype':'Employment Type','employee_type_name':title}}).insert(ignore_permissions=True)
frappe.db.commit(); created=skipped=0; ids=[]
for first,last,gender,designation,dept,dob,joining in p['people']:
 name=frappe.db.get_value('Employee',{{'employee_name':first+' '+last,'company':company}},'name')
 if name: skipped+=1; ids.append(name); continue
 try:
  doc=frappe.get_doc({{'doctype':'Employee','first_name':first,'last_name':last,'company':company,'gender':gender,'date_of_birth':dob,'date_of_joining':joining,'designation':designation,'department':dept+' - '+abbr,'status':'Active','prefered_contact_email':(first+'.'+last+'@foodprocessing.demo').lower()}})
  if employment_type_available:
   doc.employment_type = 'Full-time'
  doc.insert(ignore_permissions=True); created+=1; ids.append(doc.name)
 except Exception as ex: print(f'WARN Employee {{first}} {{last}}: {{ex}}')
frappe.db.commit(); print(f'HRMS Employees: created={{created}}, existing={{skipped}}, total={{len(ids)}}')
"""
  self._exec(script,timeout=300)
  self.ctx.cache_set('employee_names',[f'{p[0]} {p[1]}' for p in PEOPLE])
  self.ctx.cache_set('employee_designations',[p[3] for p in PEOPLE])
