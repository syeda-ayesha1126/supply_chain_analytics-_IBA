# Inventory Management Analytics — Portfolio Milestone 2

**MGT-353 Supply Chain Analytics | IBA Karachi | Instructor: Faisal Jalal**  
**Company:** Ismail Industries Limited (PSX: ISIL) | **Product:** CandyLand Chili Mili, illustrative 18 g pouch

> Illustrative model built from public information and synthetic data. Not company internal data.

## Project overview

This project extends Milestone 1 forecasting into product-specific bill of materials (BOM) modelling, synthetic inventory generation, inventory policy analysis and managerial dashboards. The model contains 26,208 daily SKU-location observations across 24 combinations and 1,092 calendar days. The assumed conversion of one Milestone 1 demand unit to one 18 g pouch is not verified company data.

- [Public GitHub repository](https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA)
- [Live interactive dashboards](https://chilimili-inventory-analytics.streamlit.app/)

## Project structure

| Folder | Contents |
|---|---|
| `00_BOM` | BOM v1.0, material and equipment masters, routing, requirements explosion, validation and BOM report |
| `01_Inventory` | Synthetic daily demand, inventory, orders, production, costs, locations, exceptions, generator and validation |
| `02_Analytics` | Final Excel workbook, analysis notebooks, inventory metrics, Excel–Python reconciliation and analytics report |
| `03_Policy` | ABC/XYZ classification, policy notebook, scenario results and reproduction checks |
| `04_Dashboards` | Dashboard screenshots and live application guide |
| `05_Documentation` | Management recommendation, AI correction log, data dictionary, ERD, assumptions, KPI catalogue and independent checks |

The original Milestone 1 forecasting workbook is retained as an input. Existing Streamlit deployment files remain in their current locations.

## Analytical methodology

Daily demand and completed-order lead-time statistics are calculated by SKU and location. Safety stock uses variable demand and lead-time uncertainty; reorder points combine expected lead-time demand with safety stock. EOQ is screened against MOQ, order multiples and capacity. Inventory performance includes fill rate, stockout observations, turnover, days of supply, ABC/XYZ and a 90-day slow-movement proxy. Excel Power Query, PivotTable and slicers support the analytical workbook.

## Policy results

The policy replay uses the first 728 days for estimation and the remaining 364 days for evaluation. The baseline is a simulated policy replay, not the historical synthetic fill rate of 82.91%.

| Scenario | Regional fill rate | Relevant modelled cost (PKR) |
|---|---:|---:|
| Baseline | 95.52% | 4,988,893 |
| Improved (95% cycle-service target) | 98.83% | 981,705 |
| Lead time +30% | 97.31% | 1,738,738 |
| Demand volatility +25% | 98.55% | 1,147,666 |
| Service target 90% | 98.49% | 1,184,349 |
| Service target 98% | 98.91% | 913,807 |
| Holding cost +20% | 98.46% | 1,092,101 |
| Supplier disruption | 88.12% | See scenario_summary.csv |

The improved policy reduces relevant modelled cost by approximately 80.3% while increasing average inventory investment by PKR 980,517. These are conditional simulation results, not realized company savings. A capped pilot is recommended subject to actual cost, capacity, supplier and demand validation.

## Reproduction

Work on a copy of the project to avoid overwriting submitted outputs. Preserve the folder structure and original Milestone 1 workbook filename. Install Python dependencies with `pip install -r requirements.txt`; install Jupyter separately if needed. Run notebooks with the working directory set to the corresponding notebook folder, following their path setup instructions.

1. Run `00_BOM/generate_bom.py` to reproduce the illustrative BOM if needed.
2. Run `01_Inventory/generate_inventory.ipynb` (or the original Python generator if retained). The generator uses seed 42.
3. Run `01_Inventory/validate_inventory.py` to reproduce extended validation.
4. Run `02_Analytics/analyze.ipynb` to reproduce inventory metrics.
5. Run `03_Policy/policy.ipynb` to reproduce ABC/XYZ and policy scenarios.
6. Open `02_Analytics/Inventory_Analytics_Final.xlsx` in desktop Excel for Power Query, formulas and interactive analysis. Optional workbook-building code requires `artifact_tool`; it does not recreate the manually finalized workbook.
7. Open the live dashboard link above or consult `04_Dashboards/README.md`.

The analysis and policy notebooks have saved execution outputs. The inventory generation notebook and optional workbook builder have not been verified by a fresh execution in the finalization phase. Do not rerun the legacy documentation generator in the final submission folder because it can overwrite revised documentation.

## Validation and limitations

Extended inventory validation and Excel–Python saved-value reconciliation are included in the respective folders. The latter is not a fresh desktop Excel recalculation. The interactive Excel stockout-rate KPI has a known filter discrepancy. The 90-day slow-movement screen is not physical lot aging; expiry, damage and cycle-count variance are not explicitly simulated. Independent SKU-location policy replay does not enforce linked production and transfer constraints. Normal-demand, independence and EOQ assumptions may fail under promotions, perishability or disruption. Network-level order demand can include internal transfers and must not be interpreted as consumer demand; multi-stage inventory turns are not financial COGS turnover.

Public evidence leads, assumed quantities and costs are documented in the BOM and evidence registers. Source verification, authentic original AI dialogue and student approval must be completed or explicitly identified as outstanding. See the management recommendation and AI usage report for further details.
