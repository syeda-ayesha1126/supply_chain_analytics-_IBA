# Chili Mili BOM v1.0 – Validation Pack (APPROVED 2026-12-10)
IBA Karachi MGT-353 · Ismail Industries Ltd (Candyland) · Academic teaching model – not company data.
Status: **APPROVED by student 2026-12-10 as BOM Version 1.0.** All dependent data generated from this version.

## 1. Milestone 2 review (summary)
22 BOM lines / 4 BOMs; IDs, parent-child links, acyclicity, mass balance and cost roll-up all reconcile. Inventory module uses identical BOM. Issues A1–A9 raised in Phase A.

## 2. Approved corrections (change log M2 → v1.0)
| ID | Change | Qty impact |
|---|---|---|
| A1 | Filled FG vs empty PKG items renamed to remove duplicate names | none |
| A2 | Spelling standard "Chili Mili" | none |
| A3 | Schema kept (columns are mandated). Definitions: `net_requirement` = standard qty before loss; `gross_usage` = qty after scrap. MRP "net requirement" (gross − on-hand − on-order + SS) is a separate Phase E field | none |
| A4 | `scrap_yield_percent` = **scrap %**, rounded (1 / 2 / 2.98) | none |
| A5 | Film scrap 2.98% retained (Option 1), documented as aligned to combined line losses | none |
| A6 | MRP/consumption uses continuous factors; whole-unit rounding only at work-order/PO level | none |
| A7 | CON-007 moulding-starch top-up added as equipment consumable (EQ-004), outside product BOM | none to BOM |
| A8 | `lead_time_days` on BOM lines = planning (high) value; simulation draws from master range | none |
| A9 | Process water = non-procured utility, excluded from PR/PO | none |
| S4 | OP-065 curing (EQ-011 new), OP-075 finishing, OP-085 check-weigh/metal-detect/code (EQ-008, EQ-010) added; synthetic costs/MOQs for CON/SP; product master fields added | none to BOM |
Build script asserts every M2 `quantity_per_parent` and `gross_usage` unchanged.

## 3. Final multilevel BOM (per parent unit)
```
L0 FG-CM-CASE  Shipping case – filled (1 pcs)
├─ L1 FG-CM-BOX  Display box – filled ×12
│  ├─ L2 FG-CM-018  18 g pouch ×24
│  │  ├─ L3 SFG-JELLY  bulk jelly 0.018 kg (scrap 1%)
│  │  │  └─ L4 RM-001…RM-013  13 ingredients (scrap 2%; 1.10556 kg wet / kg jelly)
│  │  └─ L3 PKG-001  printed film 0.0008 kg (scrap 2.98%)
│  └─ L2 PKG-002  display box empty ×1 (scrap 1%)
├─ L1 PKG-003  shipping carton empty ×1 (scrap 1%)
├─ L1 PKG-004  tape 1.5 m
└─ L1 PKG-005  label ×1
Rework: none (M2 decision). Scrap/process loss: modelled via scrap %. Indirect consumables & MRO: equipment_material_links only.
```

## 4. Process map (INFERRED, illustrative)
Receiving/QC → Weighing (EQ-001) → Cooking (EQ-002) → Dosing (EQ-003) → Depositing in starch moulds (EQ-004) → Cooling (EQ-005) → **Curing/stoving (EQ-011)** → Demoulding & starch recovery (EQ-006) → **Finishing** (EQ-006) → Pouch FFS (EQ-007) → **Check-weigh/metal detect/code (EQ-008, EQ-010)** → Display box packing (manual) → Carton packing (EQ-009).
Utilities (steam, power, compressed air), outsourced services and spares are kept outside the physical BOM. Run rates in `routing_process.csv` are ASSUMED.

## 5–6. Masters
See `material_master.csv` (35 items: 13 RM, 5 PKG, 7 CON, 10 SP; flags `procured`, `in_product_bom`), `equipment_master.csv` (11), `equipment_material_links.csv`, `supplier_category_map.csv`.

## 7. Cost roll-up (synthetic PKR, direct materials, incl. scrap)
| Level | PKR |
|---|---|
| Bulk jelly / kg | 301.55 |
| 18 g pouch (jelly 5.483 + film 0.536) | 6.019 |
| Display box filled | 156.57 |
| Shipping case filled | 1,986.35 |
| Fully packed cost per pouch (case ÷ 288) | 6.897 |

## 8. Worked example – 1,000 pouches
Full table: `Worked_Example_1000_pouches.csv`. Key: 18 kg saleable jelly ← 19.9 kg wet inputs (std) ← 20.511 kg gross inputs. Glucose 9.75 → 10.049 kg; gelatin 1.25 → 1.288 kg; film 0.80 → 0.825 kg; boxes 41.67 continuous (42 whole-unit issue); cartons 3.47 (4 issue); tape 5.21 m (6 m issue). Materials cost PKR 6,897.04 = 1,000 × 1,986.35 / 288 ✔.

**Monthly demand → components** (`Monthly_Example_100000_pouches.csv`): requirement = monthly pouch demand × exploded gross factor. 100,000 pouches → glucose 1,004.9 kg, gelatin 128.8 kg, film 82.46 kg, boxes 4,209 continuous (4,167 whole), cartons 351 (348 whole); PKR 689,705. MOQ/lot sizing and stock netting are applied afterwards in Phase E/F, never inside the BOM.

## 9. Assumptions register
VERIFIED: 18 g pouch, 24/box, 12 boxes/carton, 12-month shelf life, Candyland brand.
ASSUMED: all recipe quantities, yields (98% process, 99% packing), evaporation, film 0.8 g/pouch, tape 1.5 m/case, costs, MOQs, lead times, supplier categories, run rates, consumable allocations, spare-part costs.
INFERRED: process stages, equipment categories, Hub facility, curing step, starch moulding.

## 10. Outstanding items needing verification
Actual ingredient declaration & gel system for 18 g pack; plant/line; forming technology (starch mogul vs starchless); batch size & yields; film spec & grammage; real supplier MOQs/lead times/prices; maintenance intervals; ERP batch traceability.

## Validation checks: 11 / 11 PASS (`BOM_Validation_Checks.csv`)
