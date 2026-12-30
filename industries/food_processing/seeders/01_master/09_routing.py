"""Create product-family-specific routings to match actual processing lines."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
ROUTINGS={'Mango Juice Processing Route':[('Receiving & Incoming Inspection','Fruit & Vegetable Receiving',15),('Wash, Sort & Prepare','Washing, Sorting & Preparation',25),('Pulping & Recipe Blending','Pulping & Blending Line',30),('Cooking & Pasteurisation','Cooking & Pasteurisation Line',35),('Filling & Sealing','Filling & Sealing Line',20),('Metal Detection & Final QC','Metal Detection & Quality Lab',10),('Carton Packing & Dispatch','Carton Packing & Cold Dispatch',15)],'Tomato Ketchup Processing Route':[('Receiving & Incoming Inspection','Fruit & Vegetable Receiving',15),('Wash, Sort & Prepare','Washing, Sorting & Preparation',25),('Pulping & Recipe Blending','Pulping & Blending Line',25),('Cooking & Pasteurisation','Cooking & Pasteurisation Line',55),('Filling & Sealing','Filling & Sealing Line',25),('Metal Detection & Final QC','Metal Detection & Quality Lab',10),('Carton Packing & Dispatch','Carton Packing & Cold Dispatch',15)],'Potato Chips Processing Route':[('Receiving & Incoming Inspection','Fruit & Vegetable Receiving',15),('Wash, Sort & Prepare','Washing, Sorting & Preparation',25),('Slicing, Frying & Seasoning','Frying & Seasoning Line',35),('Filling & Sealing','Filling & Sealing Line',20),('Metal Detection & Final QC','Metal Detection & Quality Lab',10),('Carton Packing & Dispatch','Carton Packing & Cold Dispatch',15)]}
class RoutingSeeder(BaseMasterSeeder):
 label='Food Product Routings'
 priority=66
 def run(self):
  payload=json.dumps(ROUTINGS)
  script=f\"\"\"
import json
for name,rows in json.loads('''{payload}''').items():
 if not frappe.db.exists('Routing',name): frappe.get_doc({'doctype':'Routing','routing_name':name,'operations':[{'operation':r[0],'workstation':r[1],'time_in_mins':r[2]} for r in rows]}).insert(ignore_permissions=True)
frappe.db.commit()
\"\"\"
  self._exec(script,timeout=120); self.ctx.cache_set('routing_names',list(ROUTINGS))
