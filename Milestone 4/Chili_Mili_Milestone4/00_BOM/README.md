# 00_BOM – Chili Mili BOM v1.0 (mandatory BOM deliverables)
Illustrative model built from public information and synthetic data. Not company internal data. Not IIL's proprietary BOM.

| Deliverable required by the brief | File |
|---|---|
| Approved BOM prompt | `BOM_Prompt.md` (validation-and-integration prompt used) |
| AI dialogue | `BOM_AI_Dialogue.md` (this milestone) + `milestone2_original/BOM_Prompt_and_AI_Dialogue.md` |
| BOM v1.0 CSV / Excel tables | `approved_v1.0/*.csv` (product_master, bom_header, bom_lines, material_master, routing_process, equipment_master, equipment_material_links, supplier_category_map); Excel: `milestone2_original/Chili_Mili_BOM_v1.xlsx` (quantities identical) |
| Process flow | `approved_v1.0/BOM_Validation_Pack.md` §4, `routing_process.csv`; `milestone2_original/BOM_Process_Flow.md` |
| Machine / MRO map | `approved_v1.0/equipment_material_links.csv`, `milestone2_original/Machine_MRO_Map.csv` |
| BOM validation | `approved_v1.0/BOM_Validation_Checks.csv` (11/11 PASS) |
| Requirements explosion for 1,000 finished units | `approved_v1.0/Worked_Example_1000_pouches.csv`; monthly example `Monthly_Example_100000_pouches.csv` |
| Evidence / assumption register | `approved_v1.0/BOM_Validation_Pack.md` §9–10; `milestone2_original/BOM_Evidence_and_Assumptions.csv`; `../docs/evidence_assumptions_limitations.md` |
| Reproducible code | `approved_v1.0/build_v1.py` (rebuilds v1.0 from Milestone 2 tables; asserts no quantity change) |

Version history: Milestone 2 BOM (2026-11-30) → **v1.0 approved 2026-12-10**. Changes were naming/documentation only (A1–A9) plus inferred routing steps (curing, finishing, check-weigh/code), synthetic consumable/MRO costs and a moulding-starch consumable; no BOM quantity changed. Downstream datasets (`01_Inventory_v1.0/`, `data/`) carry `bom_version = 1.0`. Any future BOM change: bump version, rerun `build_v1.py`, `generate_v1_data.py`, `make_zip.py`.
Alternates/substitutes: not modelled as BOM lines – Milestone 2 records that alternatives require technical approval; in procurement, alternate *suppliers* per material are modelled through RFQs, bids and the dual-source option.
