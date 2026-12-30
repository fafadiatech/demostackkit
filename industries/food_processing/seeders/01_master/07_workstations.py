"""Food processing workstations from receiving through finished-goods dispatch."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
WORKSTATIONS=[('Fruit & Vegetable Receiving','Weigh, sample and inspect incoming produce',500),('Washing, Sorting & Preparation','Wash, sort, peel and prepare fresh produce',450),('Pulping & Blending Line','Extract mango pulp and blend juice and ketchup recipes',650),('Cooking & Pasteurisation Line','Cook ketchup and pasteurise beverage batches',800),('Frying & Seasoning Line','Slice, fry and season potato chips',750),('Filling & Sealing Line','Fill bottles and pouches, cap and seal packs',550),('Metal Detection & Quality Lab','Inspect pH, Brix, moisture, net weight and packaging integrity',450),('Carton Packing & Cold Dispatch','Case-pack, palletise and stage finished foods',350)]
class WorkstationSeeder(BaseMasterSeeder):
 label='Food Production Workstations'
 priority=62
 def run(self):
  payload=json.dumps(WORKSTATIONS)
  script=f\"\"\"
import json
for name,desc,rate in json.loads('''{payload}'''):
 if frappe.db.exists('Workstation',name): continue
 frappe.get_doc({'doctype':'Workstation','workstation_name':name,'description':desc,'hour_rate_labour':rate*.3,'hour_rate_electricity':rate*.4,'hour_rate_consumable':rate*.15,'hour_rate_rent':rate*.15}).insert(ignore_permissions=True)
frappe.db.commit()
\"\"\"
  self._exec(script,timeout=120)
  self.ctx.cache_set('workstation_names',[r[0] for r in WORKSTATIONS])
