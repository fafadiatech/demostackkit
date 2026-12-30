"""Food processing item group hierarchy."""
from __future__ import annotations
import json
from demostackkit.seeder.base import BaseMasterSeeder

GROUPS = [
    ('Raw Materials', 'All Item Groups'),
    ('Packaging Materials', 'All Item Groups'),
    ('Finished Foods', 'All Item Groups'),
    ('Fruits & Vegetables', 'Raw Materials'),
    ('Ingredients & Additives', 'Raw Materials'),
    ('Bottles & Closures', 'Packaging Materials'),
    ('Flexible Packaging', 'Packaging Materials'),
    ('Mango Juice', 'Finished Foods'),
    ('Tomato Ketchup', 'Finished Foods'),
    ('Potato Chips', 'Finished Foods'),
]

class ItemGroupSeeder(BaseMasterSeeder):
    label = 'Food Item Groups'
    priority = 20

    def run(self):
        payload = json.dumps(GROUPS)
        script = f\"\"\"
import json

# The root node is normally installed by ERPNext, but keep this seeder
# safe on a minimally initialized site as well.
if not frappe.db.exists('Item Group', 'All Item Groups'):
    frappe.get_doc({{'doctype': 'Item Group', 'item_group_name': 'All Item Groups', 'is_group': 1}}).insert(ignore_permissions=True)

# Create/repair all parent nodes before inserting their children. A previous
# partial run may have left these nodes in the database as non-group leaves.
parent_names = ['Raw Materials', 'Packaging Materials', 'Finished Foods']
for name in parent_names:
    if frappe.db.exists('Item Group', name):
        frappe.db.set_value('Item Group', name, 'is_group', 1, update_modified=False)
        frappe.db.set_value('Item Group', name, 'parent_item_group', 'All Item Groups', update_modified=False)
    else:
        frappe.get_doc({{'doctype': 'Item Group', 'item_group_name': name, 'parent_item_group': 'All Item Groups', 'is_group': 1}}).insert(ignore_permissions=True)

# Insert leaf nodes only after their parent nodes are valid group nodes.
for name, parent in json.loads('''{payload}'''):
    if name in parent_names:
        continue
    if frappe.db.exists('Item Group', name):
        frappe.db.set_value('Item Group', name, 'parent_item_group', parent, update_modified=False)
        frappe.db.set_value('Item Group', name, 'is_group', 0, update_modified=False)
    else:
        frappe.get_doc({{'doctype': 'Item Group', 'item_group_name': name, 'parent_item_group': parent, 'is_group': 0}}).insert(ignore_permissions=True)

frappe.db.commit()
\"\"\"
        self._exec(script)
