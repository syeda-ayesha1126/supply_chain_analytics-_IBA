# Candyland Chili Mili – Procurement & Sourcing Analytics (IBA MGT-353 Portfolio Milestone 4)
Ismail Industries Limited (PSX: ISIL) · Candyland Chili Mili 18 g pouch · BOM v1.0 · 24 months (2024-07-01 to 2026-06-28) · **exactly 10,000 PO lines**
Individual submission · Repository: **https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA**

> **Illustrative model built from public information and synthetic data. Not company internal data.** All transactions are SYNTHETIC (Python, seed 42). No confidential IIL records were used.

## Repository / LMS layout
| Folder | Contents |
|---|---|
| `00_BOM/` | Approved BOM v1.0 tables, BOM prompt and AI dialogue, process flow, machine/MRO map, BOM validation, 1,000-pouch explosion, evidence/assumptions (mandatory BOM deliverables) |
| `data/` | 28 brief tables + 4 supporting tables (`fx_rates_daily`, `equipment_material_links`, `capa_corrective_actions`, `validation_results`) |
| `analytics/` | KPI results, supplier scorecard, Kraljic segmentation, scenario outputs, reversal analysis, monthly trend |
| `excel/` | `Chili_Mili_S2P_Analysis.xlsx` – data tables, auditable formula KPIs reconciled to Python, gelatin decision model, BOM check, three dashboards |
| `dashboard/` | Streamlit app (`app.py`) – Procurement Manager, COO, CEO tabs with slicers |
| `screenshots/` | Dashboard exports (PNG) |
| `docs/` | This README, management recommendation, data dictionary, ERD, KPI catalogue, evidence/assumptions/limitations/AI log, validation report, Excel/Power Query guide, Power Query M |
| root | `generate_s2p.py`, `validate_s2p.py`, `analytics_s2p.py`, `build_excel.py`, `build_docs.py`, `make_zip.py`, `requirements.txt` |

## Reproduce (local or Google Colab)
```
pip install -r requirements.txt            # pandas numpy scipy openpyxl streamlit altair
python -I make_zip.py <path to Chili_Mili_v1.0 BOM/inventory folder>
streamlit run dashboard/app.py -- --data data --analytics analytics
```
`make_zip.py` regenerates the data (seed 42), runs the 111 validation checks, the analytics, the data dictionary and the Excel workbook, then writes the ZIP. Another group running it with the same seed and inputs gets byte-identical CSVs.
Excel formulas recalculate on open (Excel: Formulas > Calculate Now if needed).

## Data tables (brief names) and grain
| Table | Grain | Rows |
|---|---|---|
| company_sites_departments | site / department | 8 |
| product_bom | BOM v1.0 component line | 18 |
| materials_machines | material or machine | 46 |
| supplier_master | supplier (DOM/INT) | 51 |
| contracts_price_agreements | supplier × material × 6-month cycle (incl. volume discount tier) | 92 |
| pr_headers / pr_lines / pr_approvals | PR / PR line / approval step | ~217 / 10,000 / ~321 |
| rfq_events / supplier_bids / bid_evaluations / sourcing_awards | RFQ / bid / evaluation / award | 92 / 262 / 262 / 92 |
| po_headers / po_lines / po_approval_history | PO / **PO line** / approval step | ~6,900 / **10,000** / ~6,900 |
| shipments_asn / grn_headers / grn_lines | shipment / receipt / receipt line (1..n per PO line) | ~9,600 / ~9,600 / ~10,450 |
| quality_inspections / ncr_cases / supplier_communications | inspection / NCR / communication event | ~10,450 / ~240 / ~1,100 |
| invoice_headers / invoice_lines / three_way_match_exceptions | invoice / line (1 per GRN line) / exception | ~10,400 / ~10,400 / ~800 |
| credit_debit_notes | note | ~800 |
| payment_headers / payment_allocations | payment / allocation (m:n; partial payments) | ~10,450 each |
| **p2p_po_line_fact** | **one row per PO line; receipts, invoices, payments pre-aggregated** | 10,000 |

Demand sources on PO lines: `CHILI_MILI` (traced to BOM v1.0, carries `bom_component_id` + `bom_version`), `OTHER_CANDYLAND` (shared materials for other Candyland lines, ASSUMED 85% of shared volume, no BOM reference), `CHILI_MILI_MRO` (spares from v1.0 maintenance events), `PLANT_MRO`.

## Relationships
See `docs/ERD.md`. Chain: PR line → (1:1) PO line ← PO header; RFQ → bids → evaluations → award → contract → PO line; PO line → GRN lines (1..n) ← GRN header ← shipment; GRN line → inspection → NCR → communications / CAPA; GRN line → invoice line → 3-way exception / credit-debit note; invoice line ↔ payments via allocations.

## Avoiding double counting
Use `p2p_po_line_fact` for spend, OTIF, cycle times and savings. Never sum `po_lines.line_value_PKR` after joining to GRN, invoice or payment rows (1:n). Committed = PO value (ex-tax); invoiced = invoice net (ex-tax) or gross (incl. 18% tax); paid = allocations (incl. tax, net of notes and discounts).

## Reconciliation to BOM v1.0
Chili Mili PO quantity per material = 3,325,248 completed pouches (BOM v1.0 `production_daily`) × BOM gross factor (validated in Python and independently in Excel `BOM_Check`). Machine spares appear only through equipment/maintenance links.
