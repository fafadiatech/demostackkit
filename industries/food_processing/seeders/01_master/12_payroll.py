"""Indian payroll structures and salary assignments for the food-processing workforce."""
from __future__ import annotations
from demostackkit.seeder.payroll_seeder import PayrollSeeder as _PayrollSeederBase
ANNUAL_CTC={'Managing Director':3600000,'HR & Admin Manager':1080000,'Executive Assistant':480000,'Production Manager':1320000,'Shift Supervisor':660000,'Juice Line Operator':360000,'Ketchup Line Operator':360000,'Frying Line Operator':384000,'Packaging Operator':312000,'Sanitation Operator':264000,'Quality Assurance Manager':1200000,'Microbiologist':600000,'Food Safety Officer':660000,'QC Technician':384000,'Procurement Manager':1080000,'Buyer':480000,'Warehouse Executive':336000,'Cold Chain Coordinator':420000,'Sales Manager':1200000,'Key Account Executive':600000,'Territory Sales Executive':420000,'Finance Manager':1200000,'Accountant':540000,'Accounts Executive':360000,'Maintenance Manager':900000,'Electrical Technician':420000,'Mechanical Technician':420000}
class PayrollSeeder(_PayrollSeederBase):
 ANNUAL_CTC=ANNUAL_CTC
 FALLBACK_CTC=300000
