"""Food production fixed assets: processing, packaging, laboratory and cold-chain equipment."""
from __future__ import annotations
from demostackkit.seeder.asset_seeder import AssetCategorySeeder as _CategoryBase, AssetSeeder as _AssetBase
ASSET_CATEGORIES=['Food Processing Equipment','Packaging Line Equipment','Quality Laboratory Equipment','Cold Chain & Material Handling']
ASSETS=[
 {'asset_name':'Stainless Steel Juice Pasteuriser','category':'Food Processing Equipment','location':'Production Hall','gross_purchase_amount':1850000,'purchase_days_ago':730,'useful_life_years':10,'maintenance_required':True},
 {'asset_name':'Tomato Pulping & Ketchup Cooking Kettle','category':'Food Processing Equipment','location':'Production Hall','gross_purchase_amount':1250000,'purchase_days_ago':620,'useful_life_years':10,'maintenance_required':True},
 {'asset_name':'Continuous Potato Chip Fryer','category':'Food Processing Equipment','location':'Snack Line','gross_purchase_amount':2650000,'purchase_days_ago':550,'useful_life_years':12,'maintenance_required':True},
 {'asset_name':'Automatic Bottle Filling & Capping Machine','category':'Packaging Line Equipment','location':'Beverage Line','gross_purchase_amount':1450000,'purchase_days_ago':480,'useful_life_years':8,'maintenance_required':True},
 {'asset_name':'Nitrogen Flush Pouch Sealer','category':'Packaging Line Equipment','location':'Snack Line','gross_purchase_amount':780000,'purchase_days_ago':420,'useful_life_years':8,'maintenance_required':True},
 {'asset_name':'Digital Brix & pH Laboratory Station','category':'Quality Laboratory Equipment','location':'Quality Laboratory','gross_purchase_amount':260000,'purchase_days_ago':360,'useful_life_years':6,'maintenance_required':True},
 {'asset_name':'Walk-in Finished Goods Chiller','category':'Cold Chain & Material Handling','location':'Finished Goods Store','gross_purchase_amount':980000,'purchase_days_ago':330,'useful_life_years':10,'maintenance_required':True},
]
class AssetCategorySeeder(_CategoryBase):
 ASSET_CATEGORIES=ASSET_CATEGORIES
class AssetSeeder(_AssetBase):
 ASSETS=ASSETS
