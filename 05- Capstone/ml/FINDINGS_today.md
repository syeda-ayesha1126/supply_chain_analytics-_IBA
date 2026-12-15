# Capstone fixes – findings of 15 Dec 2026

## 1. Why every raw material shows a 49.88% "fill rate"
- Source: `02- Inventory/02_Analytics/analyze.ipynb` computes Fill rate = fulfilled_demand / gross_demand from `dashboard_fact.csv`.
- For raw and packaging materials, gross_demand = planned packs x BOM and fulfilled_demand = completed packs x BOM
  (`production_daily.csv`: mean completed 3,545 / planned 7,108 packs per day = 49.88%).
- Raw materials never actually ran out: RM-001 has 0 days with closing stock <= 0 and 0 backorders in `inventory_daily.csv`.
- **Conclusion:** the 49.88% is **production plan attainment**, mislabelled as material fill rate. The 513 "stockout days" are days where production was below plan.
- **Fix:** rename the metric for RM/PKG rows to "Production plan attainment". Report the material service level from inventory (stock available when issued), which is 100% for RM-001. Then investigate what limits production (capacity or the generator's assumption), because that is the real bottleneck.

## 2. PO delay model – baseline result (`01_PO_Delay_Baseline.ipynb`)
- Leakage-safe features, time-based split (train before Jan 2026, test Jan to Jun 2026).
- Logistic regression test ROC-AUC = **0.53**, the same as supplier history alone (0.53), so there is **essentially no predictive signal**.
- Reason: in the synthetic generator, lateness is drawn largely at random per supplier, so features known at issue date carry almost no information.
- Present this honestly. A tree model or neural network should be tried as a comparison but is not expected to change the conclusion.

## 3. The open PO data is the real risk story
Of the 296 open PO lines (PKR 6.77m by ordered value), measured against the 28 Jun 2026 cut-off:

| Promised date vs cut-off | Lines |
|---|---|
| Still in the future | 56 |
| 0–30 days overdue | 17 |
| 31–90 days overdue | 14 |
| 91–365 days overdue | 87 |
| More than 1 year overdue | 122 |

- 240 of the 296 lines are already past their promised date (PKR 4.42m). 209 are more than 90 days overdue. These are almost certainly **stale or zombie POs** that should be closed, cancelled or chased. No model is needed to flag them.
- Management action: a PO clean-up, which also corrects the open-commitment figure in the dashboards.
- Use the ML risk score only for the 56 lines that are not yet due.
