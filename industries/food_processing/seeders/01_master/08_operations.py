"""Food manufacturing operations and associated food-safety inspection specs."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
OPS=[('Receiving & Incoming Inspection','Fruit & Vegetable Receiving','Supplier lot traceability, weighment and sampling',500),('Wash, Sort & Prepare','Washing, Sorting & Preparation','Wash and prepare food-grade produce',450),('Pulping & Recipe Blending','Pulping & Blending Line','Extract pulp and blend to recipe specification',650),('Cooking & Pasteurisation','Cooking & Pasteurisation Line','Thermal processing and pasteurisation',800),('Slicing, Frying & Seasoning','Frying & Seasoning Line','Slice, fry and season potato chips',750),('Filling & Sealing','Filling & Sealing Line','Fill, cap, seal and code retail packs',550),('Metal Detection & Final QC','Metal Detection & Quality Lab','Net weight, sensory, Brix/pH and seal checks',450),('Carton Packing & Dispatch','Carton Packing & Cold Dispatch','Pack cases, palletise and stage orders',350)]
class OperationSeeder(BaseMasterSeeder):
 label='Food Production Operations'
 priority=64
 def run(self):
  payload=json.dumps(OPS)
  script=f\"\"\"
import json
for name,ws,desc,cost in json.loads('''{payload}'''):
 if not frappe.db.exists('Operation',name): frappe.get_doc({'doctype':'Operation','name':name,'workstation':ws,'description':desc,'operating_cost':cost}).insert(ignore_permissions=True)
frappe.db.commit()
\"\"\"
  self._exec(script,timeout=120)
  self.ctx.cache_set('operation_names',[r[0] for r in OPS]); self.ctx.cache_set('qc_operation_name','Metal Detection & Final QC')
  self.ctx.cache_set('qc_inspection_parameters',[('Brix (°Bx)',11,16),('pH',3.2,4.5),('Net Weight (g)',95,105),('Moisture (%)',1,5),('Seal Integrity (0/1)',1,1)])
