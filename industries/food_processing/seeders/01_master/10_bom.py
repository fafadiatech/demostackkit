"""Submitted recipe BOMs for three finished food SKUs (batch of 100 retail units)."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder
BOMS=[{'item':'FHF-FG-001','qty':100,'routing':'Mango Juice Processing Route','items':[('FHF-RM-001',115,'Kg',38),('FHF-RM-004',8,'Kg',65),('FHF-RM-005',.15,'Kg',420),('FHF-PK-001',100,'Nos',8),('FHF-PK-002',100,'Nos',1.8)]},{'item':'FHF-FG-002','qty':100,'routing':'Tomato Ketchup Processing Route','items':[('FHF-RM-002',125,'Kg',32),('FHF-RM-006',12,'Kg',48),('FHF-RM-007',2,'Kg',22),('FHF-RM-008',1.2,'Kg',180),('FHF-PK-003',100,'Nos',4.5),('FHF-PK-004',100,'Nos',1.2)]},{'item':'FHF-FG-003','qty':100,'routing':'Potato Chips Processing Route','items':[('FHF-RM-003',145,'Kg',28),('FHF-RM-009',22,'Litre',135),('FHF-RM-010',4,'Kg',160),('FHF-PK-005',100,'Nos',5),('FHF-PK-006',100,'Nos',1.5)]}]
class BOMSeeder(BaseMasterSeeder):
 label='Food Recipe Bills of Materials'
 priority=68
 def run(self):
  payload=json.dumps(BOMS); company=self.ctx.industry_config.company.name
  script=f\"\"\"
import json
for r in json.loads('''{payload}'''):
 if frappe.db.count('BOM',{'item':r['item'],'docstatus':1}): continue
 doc=frappe.get_doc({'doctype':'BOM','company':'{company}','item':r['item'],'quantity':r['qty'],'with_operations':1,'routing':r['routing'],'is_active':1,'is_default':1,'items':[{'item_code':i[0],'qty':i[1],'uom':i[2],'stock_uom':i[2],'conversion_factor':1,'rate':i[3]} for i in r['items']]})
 doc.insert(ignore_permissions=True); doc.submit()
frappe.db.commit()
print('Food BOMs: 3 recipe BOMs created or already present')
\"\"\"
  self._exec(script,timeout=300)
