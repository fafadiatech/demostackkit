# FreshHarvest Foods — ERPNext v16 + HRMS Industry Demo

Run: `demostackkit up food_processing`

A mid-sized Indian packaged-food manufacturer with three product lines:

- **Alphonso Mango Juice, 1L:** mango pulp, sugar and citric acid; recipe blending, pasteurisation, bottle filling and sealing.
- **Tomato Ketchup, 1kg:** fresh tomatoes, sugar, salt and spices; washing, pulping, cooking and pouch filling.
- **Masala Potato Chips, 200g:** chip-grade potatoes, sunflower oil and seasoning; slicing, frying and nitrogen-flush packing.

## Manufacturing and commercial coverage

Ingredient and packaging item masters; farm, ingredient and packaging suppliers; retail, wholesale, hospitality and institutional customers; food warehouses; production workstations, operations and product-family routings; three submitted recipe BOMs; purchase orders; quality inspections; and shared manufacturing/selling flows for production, job cards, sales orders, delivery notes, invoices and accounting.

## HRMS coverage

The industry installs the Frappe HRMS app and seeds a 27-person workforce across Executive & Administration, Production, Quality & Food Safety, Procurement & Supply Chain, Sales & Marketing, Finance & Accounts and Maintenance. Explicit seeders cover employees, payroll setup, leave policy/allocations/applications, shifts, attendance, advances, expense claims, training programmes/events and job openings. A final schema-driven coverage pass discovers DocTypes belonging to installed HRMS modules and attempts to create at least one record for every eligible empty DocType using its live Frappe metadata and existing linked records. Child-table, single, virtual and framework DocTypes are excluded. The run prints a per-DocType coverage report (created, already populated, intentionally skipped, or requiring a specialised seeder); records with unresolved mandatory links or unsupported validation rules are reported rather than falsely marked as complete. This is best-effort dynamic coverage and must be checked against the installed HRMS v16 build.

## Traceability and quality

Fresh produce, ingredients and finished foods are batch and expiry tracked. QC specifications include Brix, pH, net weight, moisture and seal integrity. Three original product packshot illustrations are attached to the finished Item records.

## Recipe caution

BOM quantities and process parameters are illustrative demo assumptions, not validated commercial recipes or food-safety instructions. Adapt them to approved formulations, process validation and applicable food regulations before operational use.
