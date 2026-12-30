# FreshHarvest Foods — ERPNext v16 Industry Demo

Run: `demostackkit up food_processing`

A mid-sized Indian packaged-food manufacturer with three made-to-stock product lines:

- **Alphonso Mango Juice, 1L:** mango pulp, sugar and citric acid; recipe blending, pasteurisation, bottle filling and sealing.
- **Tomato Ketchup, 1kg:** fresh tomatoes, sugar, salt and spices; washing, pulping, cooking and pouch filling.
- **Masala Potato Chips, 200g:** chip-grade potatoes, sunflower oil and seasoning; slicing, frying and nitrogen-flush packing.

The industry includes ingredients and packaging item masters; farm, ingredient and packaging suppliers; retail, wholesale, hospitality and institutional customers; food warehouses; production workstations, operations and product-family routings; three submitted recipe BOMs; purchase orders; and outgoing quality inspections. Shared manufacturing and selling seeders generate production plans/work orders/job cards, sales orders, delivery notes, invoices and accounting records based on the volumes in industry.yaml.

## Traceability and quality

Fresh produce, food ingredients and finished product SKUs use batch/expiry tracking for lot lineage and shelf-life demonstrations. QC specifications include Brix, pH, net weight, moisture and seal integrity. Product images are attached to all three finished Item records.

## Recipe caution

BOM quantities and process parameters are illustrative demo assumptions, not validated commercial recipes or food-safety instructions. Adapt them to the plant's approved formulations, process validation and applicable food regulations before operational use.
