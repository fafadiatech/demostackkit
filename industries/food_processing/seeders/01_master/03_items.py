"""Create ingredient, packaging and finished-food items; populate shared seeder caches."""
from __future__ import annotations

import csv
import json

from demostackkit.seeder.base import BaseMasterSeeder

_FG = {"Mango Juice", "Tomato Ketchup", "Potato Chips"}
_RM = {"Fruits & Vegetables", "Ingredients & Additives", "Bottles & Closures", "Flexible Packaging"}


class ItemSeeder(BaseMasterSeeder):
    label = "Food Items (ingredients, packaging and finished goods)"
    priority = 30

    def validate(self):
        path = self.ctx.industry_config.industry_dir / self.ctx.industry_config.data.items
        return [] if path.exists() else [f"Items CSV not found: {path}"]

    def run(self):
        path = self.ctx.industry_config.industry_dir / self.ctx.industry_config.data.items
        with open(path, newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))

        payload = json.dumps(rows)
        uoms = json.dumps(sorted({row["stock_uom"] for row in rows if row.get("stock_uom")}))

        # Keep the generic Item fields aligned with the proven ingredientmfg/chemical
        # seeders. Food-specific batch/expiry fields are only added when enabled.
        script = f"""
import json

for uom in json.loads('''{uoms}'''):
    if not frappe.db.exists('UOM', uom):
        frappe.get_doc({{'doctype': 'UOM', 'uom_name': uom}}).insert(ignore_permissions=True)

# ERPNext v16 blocks batch-enabled Items unless this Stock Settings
# feature flag is enabled. Food processing requires batch traceability.
frappe.db.set_single_value('Stock Settings', 'enable_serial_and_batch_no_for_item', 1)
frappe.db.commit()

items = json.loads('''{payload}''')
created = skipped = 0
for row in items:
    if frappe.db.exists('Item', row['item_code']):
        skipped += 1
        continue

    doc = frappe.get_doc({{
        'doctype': 'Item',
        'item_code': row['item_code'],
        'item_name': row['item_name'],
        'item_group': row['item_group'],
        'stock_uom': row['stock_uom'],
        'description': row.get('description', ''),
        'is_stock_item': int(row.get('is_stock_item', 1)),
        'is_sales_item': int(row.get('is_sales_item', 0)),
        'is_purchase_item': int(row.get('is_purchase_item', 1)),
        'valuation_rate': float(row.get('valuation_rate') or 0),
        'standard_rate': float(row.get('selling_rate') or row.get('valuation_rate') or 0),
        'has_batch_no': int(row.get('has_batch_no', 0)),
        'has_expiry_date': int(row.get('has_expiry_date', 0)),
        'shelf_life_in_days': int(row.get('shelf_life_in_days') or (365 if int(row.get('has_expiry_date', 0)) else 0)),
    }})
    doc.insert(ignore_permissions=True)
    created += 1

frappe.db.commit()
print(f"Food Items: created={{created}}, skipped={{skipped}}")
"""
        self._exec(script, timeout=180)

        self.ctx.cache_set("item_codes", [row["item_code"] for row in rows])
        self.ctx.cache_set(
            "fg_item_codes",
            [row["item_code"] for row in rows if row["item_group"] in _FG],
        )
        self.ctx.cache_set(
            "rm_item_codes",
            [row["item_code"] for row in rows if row["item_group"] in _RM],
        )
        self.ctx.cache_set(
            "rm_items",
            [
                {
                    "item_code": row["item_code"],
                    "stock_uom": row["stock_uom"],
                    "valuation_rate": float(row["valuation_rate"]),
                }
                for row in rows
                if row["item_group"] in _RM
            ],
        )
        self.ctx.cache_set(
            "item_valuation_by_code",
            {row["item_code"]: float(row["valuation_rate"]) for row in rows},
        )
