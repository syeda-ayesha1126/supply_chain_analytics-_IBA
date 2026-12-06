# Inventory policy analysis — Milestone 2
Ismail Industries Limited | CandyLand Chili Mili | MGT-353

Illustrative model built from public information and synthetic data. Not company internal data.

## Files and reproduction
- `policy.ipynb`: executed notebook, including ABC/XYZ classification and eight policy scenarios. Run from the project root or 03_Policy with pandas, numpy and Jupyter installed. It reads 01_Inventory/dashboard_fact.csv, costs_and_policy.csv, replenishment_orders.csv and 02_Analytics/inventory_metrics.csv; rerunning overwrites the three result CSVs.
- `abc_xyz.csv`: 24 SKU-location classifications.
- `scenario_detail.csv`: 192 SKU-location/scenario results.
- `scenario_summary.csv`: eight aggregate scenario results.
- `Policy_Reproduction_Check.csv`: all three outputs independently regenerated from copies of the supplied inputs and compared field by field (relative tolerance 1e-10, absolute tolerance 1e-8).

## Method
ABC uses annual gross requirements value, separately for materials and finished goods; threshold-crossing items remain in the preceding class (80%, 95%). XYZ uses CV thresholds 0.5 and 1. Training covers the first 728 days; testing covers the final 364 days. Lead-time samples use receipts before the test cutoff, with assumed fallback values when history is unavailable. Random draws use seed 42 plus policy row index. The baseline uses the assumed current policy; improved policies use calculated reorder points and order quantities. Capacity constrains inventory position; MOQ and lot multiples apply. Disruption adds ten days to 15% of potential order days.

## Interpretation
The baseline replay has 95.52% regional fill and PKR 4,988,893 relevant cost; improved 95% cycle-service policy has 98.83% regional fill and PKR 981,705 relevant cost. The cost reduction is approximately 80.3%, with approximately PKR 980,517 additional average inventory investment. The 98% target has lower simulated relevant cost but higher inventory investment than the 95% target; consider it for critical items subject to cash and capacity constraints. Disruption lowers regional fill to 88.12%.

## Limitations and decision conditions
This is independent SKU-location lost-sales replay, not observed company performance or a linked production/transfer simulation. Opening pipelines are omitted. Regional fill excludes HUB and components; inventory value includes multiple stages. Relevant cost includes holding, ordering and shortage costs, not purchasing or overhead. Volatility stress clips negative demand and may change the mean. Cycle service is not fill rate. Normal-demand and independent lead-time assumptions may fail for intermittent demand, promotions and correlated disruptions. Actual lot aging, expiry and damage are not inferred. Cash limits, perishability, different cost assumptions or linked network constraints may change the recommendation. The 95% policy is a pilot candidate, not a proven global optimum.
