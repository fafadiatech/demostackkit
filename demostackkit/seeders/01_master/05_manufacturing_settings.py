"""Shared Manufacturing Settings seeder for v16.62+ compatibility."""

from __future__ import annotations

from demostackkit.seeder.base import BaseMasterSeeder


class ManufacturingSettingsSeeder(BaseMasterSeeder):
    """Enable Operations & Job Cards in Manufacturing Settings when present.

    ERPNext v16.62+ added ``Manufacturing Settings.enable_operations_and_job_cards``
    (default 0) and rejects BOMs with ``with_operations=1`` unless it is enabled.
    """

    label = "Manufacturing Settings"
    priority = 5

    def run(self) -> None:
        cfg = self.ctx.industry_config
        if "Manufacturing" not in cfg.modules:
            return

        script = """
if not frappe.db.exists('DocType', 'Manufacturing Settings'):
    print('Manufacturing Settings: DocType not present, skipping')
else:
    meta = frappe.get_meta('Manufacturing Settings')
    if meta.has_field('enable_operations_and_job_cards'):
        ms = frappe.get_single('Manufacturing Settings')
        if not ms.get('enable_operations_and_job_cards'):
            ms.enable_operations_and_job_cards = 1
            ms.save(ignore_permissions=True)
            frappe.db.commit()
            print('UPDATED: Manufacturing Settings.enable_operations_and_job_cards = 1')
        else:
            print('OK: Manufacturing Settings.enable_operations_and_job_cards already 1')
    else:
        print('OK: Manufacturing Settings has no enable_operations_and_job_cards field')
"""
        self._exec(script)
