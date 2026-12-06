# Inventory analytics — Milestone 2
Ismail Industries Limited | CandyLand Chili Mili | MGT-353

Illustrative model built from public information and synthetic data. Not company internal data.

## Files
- `Inventory_Analytics_Final.xlsx`: primary desktop Excel workbook with Power Query, data model, PivotTable and slicers.
- `Inventory_Analytics.xlsx`: earlier reference workbook, not the final submission workbook.
- `analyze.ipynb`: executed inventory analysis; reads the three input CSVs in `01_Inventory` and writes `inventory_metrics.csv`.
- `build_workbook.ipynb`: optional reference workbook builder; requires artifact_tool and does not recreate the final manual Power Query workbook.
- `inventory_metrics.csv`: 24 SKU-location analytical records.
- `Excel_Python_Reconciliation.csv`: 240 comparisons of saved Excel values against Python, all passing (absolute tolerance 1e-6, relative tolerance 1e-8).
- `02_Inventory_Analytics_Report.docx`: consolidated methodology and findings.

## Analytical workflow
1. Clean and join daily demand and inventory at date/SKU/location grain; join policy at SKU/location grain. Aggregate completed orders separately.
2. Calculate mean daily gross demand and sample standard deviations of demand and completed lead times. Missing lead history uses the assumed policy midpoint and zero lead SD; provisional only.
3. Safety stock = Z × sqrt(L × demand SD² + mean demand² × lead SD²); ROP = mean demand × L + safety stock. Base cycle service target 95%.
4. EOQ = sqrt(2 × annual demand × order cost / annual holding cost). Round up to MOQ and lot multiple; screen capacity separately.
5. Calculate fill rate, turns, days supply, annual demand value, CV and closing value. ABC/XYZ results are in 03_Policy; slow-mover screen in 05_Documentation.
6. Baseline/improved replay and sensitivity results are in 03_Policy.
7. Assumptions and limitations are discussed in the analytical report and policy README.

## Reproduction and checks
Open analyze.ipynb from the project root or 02_Analytics with a Python 3 kernel and run all cells. The original notebook was executed in an isolated copy of the project inputs; regenerated inventory_metrics.csv matched the supplied CSV exactly. The reconciliation reads saved Excel cell values Y2:AH25 in Inventory calculations; no desktop refresh was performed. Do not overwrite the final workbook with the reference builder. Refresh Power Query in desktop Excel after correcting local CSV paths if necessary.

## Limitations
The Excel pivot stockout rate previously failed to respond correctly to SKU/location selections; use SKU-location stockout days divided by observation days for full-history comparisons. This is not a validation of interactive filters. Physical lot aging, expiry and damage are not explicitly simulated. Do not aggregate mixed physical units or count internal transfers as consumer demand. The optional workbook builder was not executed in this phase.
