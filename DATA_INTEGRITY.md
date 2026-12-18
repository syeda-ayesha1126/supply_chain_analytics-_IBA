# Data integrity: actual vs synthetic

| Type | What | Where | How it was produced |
|---|---|---|---|
| **REAL (published)** | 18 facts from the Ismail Industries Annual Report 2025: sales, cost of sales, inventory days and turnover, employees, solar capacity, certifications, climate risks | `Data/Real Data/IIL_Annual_Report_2025_facts.csv` | Copied from the published report; each row carries its PDF page |
| **REAL (public)** | Plant location (H.I.T.E., Hub), product ingredients, brand portfolio | Milestone 4 `company_sites_departments.csv`, BOM evidence files | Public sources; tagged REAL / INFERRED / ILLUSTRATIVE row by row |
| **SYNTHETIC** | Weekly demand (156 weeks), daily inventory and production, shipments, network costs, 10,000 PO lines and the full procure-to-pay chain | Milestones 1–4 data folders | Python generators with fixed seed 42, calibrated to public scale; frozen before model comparison (M1 Freeze Audit) |
| **ASSUMED** | Lead times, unit costs, service levels, freight rates, emission factor, cost of a missed or false alert | Assumption registers in each milestone; capstone README | Documented with the reason for each value |

## Validation
- Milestone 4: 111 of 111 automated checks pass (`Milestone 4/Chili_Mili_Milestone4/data/validation_results.csv`).
- Milestone 3: 28 checks plus a hand-checked MILP solution (`03- Network Sourcing/outputs/validation_report.md`).
- Milestone 2: Excel vs Python reconciliation and independent checks (`02- Inventory/05_Documentation`).
- Capstone: demand agrees within 1–2% across milestones; PO quantities equal BOM requirements for all 17 materials (`05- Capstone/integration/01_Golden_Thread.ipynb`); the M1 forecast is re-produced exactly (WAPE 6.98%, 414,504 pouches).

## Known issues and how they were handled
| Issue | Handling |
|---|---|
| `Data/Synthetic Data/ChilliMilli_Synthetic_Weekly_Demand.csv` is at a different scale (~1m units/week) | Class practice file; **not used** in the milestone chain |
| Milestone 2 reported a 49.88% "fill rate" for every raw material | It was production plan attainment (completed ÷ planned packs), not material availability; Milestone 4 inventory v1.0 is the version used in the capstone |
| 209 open PO lines are more than 90 days past their promised date | Reported as a data-quality and control finding (stale POs), not as real open commitments |
| PO delays are close to random in the synthetic data | Stated openly; no ML model deployed |
| Missing values | None in the demand history (M1 audit); new suppliers without 5 past receipts get a portfolio-average late rate in the ML features |
