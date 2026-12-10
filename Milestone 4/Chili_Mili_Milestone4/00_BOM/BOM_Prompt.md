# REVISED BOM VALIDATION AND INTEGRATION PROMPT

**Company:** Ismail Industries Limited (PSX: IIL)  
**Brand:** Candyland  
**Selected Product:** Chilli Milli  
**Sector:** FMCG / Confectionery Manufacturing  
**Project:** IBA Karachi, Supply Chain Analytics (MGT-353)  
**BOM Source:** Previously developed BOM from Milestone 2

## ROLE

Act as a senior product engineer, confectionery manufacturing specialist, supply chain planner, procurement analyst and BOM data architect with extensive experience in FMCG manufacturing.

I am an IBA Karachi Supply Chain Analytics student developing an integrated Supply Chain Analytics project for **Ismail Industries Limited**, focusing on its Candyland product, **Chilli Milli**.

For this project, I have already developed a Bill of Materials (BOM) in Milestone 2. I will use that existing BOM as the foundation for generating inventory, procurement and production transaction data.

Your task is NOT to develop an entirely new BOM. Your task is to examine, validate, standardize and prepare my existing Milestone 2 BOM for integration into the supply chain analytics model.

This is an academic teaching model. Do not present illustrative assumptions as actual confidential specifications of Ismail Industries.

## PHASE A: EXISTING BOM REVIEW

First, examine the BOM I provide from Milestone 2.

1. Identify the finished product, product SKU, pack size and output unit.
2. Examine all raw materials, ingredients, packaging materials and components.
3. Review the quantities required for each finished product.
4. Check whether the units of measurement are consistent.
5. Identify missing components, duplicate materials, inconsistent naming and unrealistic quantities.
6. Identify any missing manufacturing stages or equipment relationships.
7. Distinguish between actual information provided in my BOM and assumptions introduced for academic modelling.

Do not silently change any existing BOM quantity or material. Highlight proposed corrections and explain why they are necessary.

## PHASE B: BOM STRUCTURE AND MANUFACTURING PROCESS

Using the existing BOM, establish a logical multilevel product structure for Candyland Chilli Milli.

Organize the BOM into:

1. Finished product
2. Ingredients and raw materials
3. Packaging materials
4. Intermediate products or subassemblies, where applicable
5. Indirect production consumables
6. Process losses and scrap
7. Rework, where applicable

Develop a logical manufacturing process map for the product.

Identify relevant manufacturing stages and associated equipment. Keep equipment, utilities, maintenance spares and outsourced services separate from the physical product BOM.

Do not invent confidential manufacturing machinery or recipes. Clearly label illustrative assumptions.

## PHASE C: DATA STRUCTURE AND MASTER TABLES

Prepare the existing BOM for integration into the following Excel or database tables:

1. product_master.csv
2. bom_header.csv
3. bom_lines.csv
4. material_master.csv
5. routing_process.csv
6. equipment_master.csv
7. equipment_material_links.csv
8. supplier_category_map.csv

The BOM lines table must contain:

- bom_id
- version
- effective_from
- parent_sku
- component_id
- component_name
- level
- component_type
- quantity_per_parent
- parent_output_uom
- component_uom
- conversion_factor
- gross_usage
- scrap_yield_percent
- net_requirement
- sourcing_type
- lead_time_days
- unit_cost_PKR
- MOQ
- criticality
- provenance_tag
- source_or_assumption
- low_base_high_range

Preserve the original Milestone 2 BOM quantities unless a correction is explicitly approved.

Use consistent material IDs, product IDs, equipment IDs and supplier category IDs across all tables.

## PHASE D: MATHEMATICAL VALIDATION

Perform the following checks:

1. Verify all parent-child relationships.
2. Validate material quantities and unit conversions.
3. Check BOM calculations for the selected output basis.
4. Verify gross material requirements and net requirements.
5. Account for assumed scrap and production yield.
6. Check the total material cost per finished unit.
7. Identify missing or circular BOM relationships.
8. Verify that all materials referenced in the BOM exist in material_master.csv.

Provide a worked example showing the material requirements for 1,000 finished Chilli Milli units.

Also demonstrate how monthly finished-product demand translates into component-level material requirements.

Clearly distinguish between the original BOM quantities and any additional assumptions.

## PHASE E: INTEGRATION WITH INVENTORY ANALYTICS

The approved Milestone 2 BOM must become the foundation of Inventory Analytics.

Use the BOM to establish relationships between:

- Finished-product demand
- Raw material requirements
- Packaging material requirements
- Opening inventory
- Material consumption
- Closing inventory
- Reorder points
- Safety stock
- Stockout events
- Inventory valuation
- Material replenishment

Ensure that material consumption is mathematically linked to production quantities through the approved BOM.

Do not generate arbitrary inventory consumption figures that contradict BOM requirements.

## PHASE F: INTEGRATION WITH PROCUREMENT ANALYTICS

Use the SAME approved BOM to generate procurement-related data.

Include:

- Purchase requisitions (PRs)
- Requests for quotations (RFQs)
- Purchase orders (POs)
- Goods receipts
- Supplier information
- Material-specific purchasing prices
- Supplier lead times
- Minimum order quantities
- Supplier delivery performance
- Purchase price variance
- Machine maintenance and MRO purchasing

Procurement quantities must be linked to material requirements, available inventory, safety stock and replenishment decisions.

Machine spare parts and MRO materials must be linked through equipment and maintenance records, not treated as ingredients in the finished product.

## PHASE G: FINAL VALIDATION AND APPROVAL

Before generating synthetic transaction data, present:

1. Existing Milestone 2 BOM review.
2. Proposed corrections, if any.
3. Final multilevel BOM.
4. Product and manufacturing process map.
5. Material master.
6. Equipment master and material relationships.
7. Cost roll-up.
8. Worked example for 1,000 finished units.
9. Assumptions register.
10. Outstanding items requiring verification.

**IMPORTANT: STOP AT THIS STAGE AND WAIT FOR MY APPROVAL.**

Do not proceed to transaction data generation until I approve the validated BOM.

After approval:

- Save the approved BOM as Version 1.0.
- Generate Excel-ready CSV tables.
- Maintain consistent IDs across every dataset.
- Provide reproducible Python code using a fixed random seed of 42.
- Ensure that all synthetic inventory and procurement transactions are mathematically consistent with the approved BOM.

If the BOM is subsequently changed, document the version change and regenerate all dependent data where necessary.

## NON-NEGOTIABLE REQUIREMENTS

1. Use my existing Milestone 2 BOM as the primary source.
2. Never create a second, conflicting BOM.
3. Never silently modify original quantities.
4. Clearly distinguish actual inputs from illustrative assumptions.
5. Maintain mathematical consistency across all datasets.
6. Ensure Inventory Analytics and Procurement Analytics use exactly the same approved BOM.
7. Do not claim that illustrative data represents confidential Ismail Industries operational data.
8. Prioritize traceability, data integrity and realistic FMCG supply chain relationships.

I will now provide my existing Milestone 2 BOM. Begin with Phase A only.