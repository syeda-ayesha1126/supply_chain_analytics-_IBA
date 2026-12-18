# Capstone: Chili Mili Supply Chain Control Tower

**From data to decisions.** One decision-support system that connects every milestone (forecasting, inventory, network, procurement, risk and ESG) and tells management what to do next.

> All operational data SYNTHETIC (seed 42), calibrated to public information. Not Ismail Industries internal data. Published company figures are tagged **REAL** with their annual-report page.

## Business problem
Customers are served (100% fill rate), but the factory makes only **80% of its production plan** because key materials (above all glucose syrup) run short. Suppliers deliver on time and in full only **84.8%** of the time, gelatin depends on one supplier for 73% of spend, and **209 open POs** are more than 90 days late. *Which decisions restore reliable supply at the lowest working capital?*

## Folder contents
| Folder / file | What it does |
|---|---|
| `control_tower/app.py` | The Streamlit Control Tower (4 dashboards, 5 live scenarios) |
| `integration/01_Golden_Thread.ipynb` | Proves the milestones are one chain: demand agrees within 1–2%, POs match the BOM for all 17 materials |
| `integration/02_Forecast_to_Materials.ipynb` | Reproduces the M1 forecast (WAPE 6.98%, 414,504 pouches) and converts it into material requirements vs stock |
| `ml/01_PO_Delay_Baseline.ipynb` | Leakage-safe PO delay model, time-based split, risk register for the 296 open POs |
| `ml/02_Model_Comparison.ipynb` | Logistic regression vs gradient boosting vs neural network; cost-based threshold; false negatives and false positives |

## The four dashboards (as in the capstone guidelines, section 5)
| Dashboard | Main content |
|---|---|
| **CEO / Executive** | **Business value panel: management ticks the actions it approves and sees yearly savings (PKR 1.12m/yr available), one-off cash, risk avoided and commitments to verify, never added together**; six KPIs vs target; published company context (inventory turnover 5.34×, 68 days); why production is lost; scenario outlook; up to 7 priority actions with owner and PKR impact; network decision (MILP) |
| **Procurement & Supplier** | Category filter and one-supplier drill-down (KPIs + its open POs); payment terms and discount opportunities; PR-to-PO time, OTD, price variance, match exceptions; monthly OTIF vs 95% target; supplier risk quadrant; open-PO ageing; spend by category; scorecard and Kraljic |
| **Inventory & User Department** | Criticality and material-type filters; excess and slow-moving stock list; Forecast vs actual and next 12 weeks; weeks of demand covered vs lead time; stock health chart; exception list; live safety stock and reorder point |
| **Predictive Risk & ESG** | Risk heat map (9 risks); ML results and alert-policy costs; five POs needing attention; freight CO₂e by network design; real IIL ESG disclosures |

## Executive Decision Challenge (sidebar buttons)
| Scenario | Result shown live |
|---|---|
| 1 · Demand +20% | Materials needing action 1 → 3; PKR 0.48m to order; network fill rate falls to 84% (plant capacity) |
| 2 · Lead time +7 days | 3 materials need action; PKR 0.50m to order |
| 3 · Five POs need attention | Action card + the five recently late A-class POs |
| 4 · Inventory −10% | −10.7% by lowering B/C service level to 90% and B/C order size by 30%; A-class protected |
| 5 · Gelatin delayed 30 days | ~18,400 pouches of production at risk; expedite / second supplier / re-sequence |

## Method notes
- **Analytical layers:** descriptive (KPIs), diagnostic (production lost by material, supplier quadrant), predictive (forecast, scenarios, ML test), prescriptive (rule-based actions).
- **Optimisation:** only the network decision (Milestone 3 PuLP MILP). All alerts and actions are documented **business rules**, not optimisation.
- **Formulas:** SS = z·√(L·σd² + d²·σL²); ROP = d·L + SS; days of cover = on hand ÷ daily use; forecast accuracy = 100 − WAPE.
- **ML:** target = PO line late (last receipt after promised date). Features known at PO issue only; generator parameters (`on_time_prob`, `risk_tier`) and all post-delivery fields excluded. Train before Jan 2026, test Jan–Jun 2026. Test ROC-AUC 0.49–0.54 for all three models. **No model is deployed**; following up every open PO is the cheapest policy under the stated cost assumptions.

## Run
```bash
pip install -r requirements.txt
streamlit run "05- Capstone/control_tower/app.py"
```
The app reads outputs already saved in the repo. To re-run notebooks: `pip install -r requirements-notebooks.txt`, then run them top to bottom.

## Limitations
- Synthetic data: results show the method and decisions, not IIL's actual performance.
- PO delays in the synthetic data are close to random given what is known at issue, so no model can predict them well.
- Risk likelihood and impact scores are team judgements backed by evidence; PKR costs of missed and false alerts are assumptions.
- Freight CO₂e uses a UK emission factor; the comparison between network designs is more reliable than the absolute tonnes.
