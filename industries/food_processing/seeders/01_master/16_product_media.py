"""Attach generated product images to finished food Item records."""
from __future__ import annotations
from demostackkit.seeder.subassembly_seeder import ItemMediaSeeder as _Base
ITEM_MEDIA=[{'item_code':'FHF-FG-001','image':'images/mango_juice.svg'},{'item_code':'FHF-FG-002','image':'images/tomato_ketchup.svg'},{'item_code':'FHF-FG-003','image':'images/potato_chips.svg'}]
class ItemMediaSeeder(_Base):
 ITEM_MEDIA=ITEM_MEDIA
