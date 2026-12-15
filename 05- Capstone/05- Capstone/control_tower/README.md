# Chili Mili Supply Chain Control Tower

One Streamlit app that brings every milestone together: forecasting (M1), inventory v1.0 (M2/M4), network MILP (M3), procurement (M4) and the capstone PO risk register.

> Synthetic data calibrated to public information. Not Ismail Industries internal data.
> Alerts and actions are documented **business rules**. Only the network recommendation comes from optimisation (PuLP MILP, M3).

## Run (from the repository root)
```bash
pip install streamlit altair pandas numpy
# create the risk register first (once):
#   run 05- Capstone/ml/01_PO_Delay_Baseline.ipynb
streamlit run "05- Capstone/control_tower/app.py"
```
Offline backup: run it locally before the demo. It needs no internet.

## Views
| Tab | Question it answers |
|---|---|
| CEO / COO | What is happening, and what are the 7 priority actions? |
| Procurement & Suppliers | Spend, PR-to-PO time, OTD, PPV, supplier risk ranking, open-PO ageing, Kraljic |
| Inventory & Production | Live SS / ROP / days of cover, order-now list, inventory value under the scenario |
| Predictive Risk | ML status (AUC 0.53, explained honestly), 5 POs needing attention, full register |
| Network | MILP result and stress tests (DC loss, demand +20%) |

## Executive Decision Challenge (sidebar)
| Scenario | How to set it | What to point at |
|---|---|---|
| Demand +20% | Demand slider = 20 | RM-001 and RM-003 fall below ROP; inventory +4.5%; Network tab: fill rate ~84% (capacity limit) |
| Lead time +7 days | Lead-time slider = 7 | Same two materials flagged; PKR ~0.50m to order now |
| 5 POs need attention | Predictive Risk tab | Table of the five POs |
| Inventory −10% | Service level 98% → 90% | Only −8.3%, so service cuts alone do not reach −10%; order sizes on C items must also change |
| Critical material delayed | Choose RM-003 (gelatin), delay 30 days | Stock covers ~26 days, so the gap shows pouches at risk |

## Formulas
SS = z·√(L·σd² + d²·σL²) · ROP = d·L + SS · days of cover = on hand / daily use · forecast accuracy = 100 − WAPE (M1 holdout).
