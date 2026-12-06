# 📦 Inventory Management Analytics — Chili Mili (Milestone 2)

[![Live app](https://img.shields.io/badge/Live%20app-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://chilimili-inventory-analytics.streamlit.app/)
![Python](https://img.shields.io/badge/Python-pandas%20%7C%20plotly-3776AB?logo=python&logoColor=white)
![Excel](https://img.shields.io/badge/Excel-Power%20Query%20%2B%20Slicers-217346?logo=microsoftexcel&logoColor=white)
![Checks](https://img.shields.io/badge/Excel%E2%80%93Python%20checks-240%2F240%20passed-brightgreen)
![Data](https://img.shields.io/badge/data-synthetic-lightgrey)

**MGT-353 Supply Chain Analytics · IBA Karachi · Instructor: Faisal Jalal**
Company: Ismail Industries Limited (PSX: ISIL) · Product: CandyLand Chili Mili, illustrative 18 g pouch

> ⚠️ Illustrative model built from public information and synthetic data. Not company internal data.

---

## The question
How much stock should Chili Mili hold of each ingredient, packaging item and finished pouch, and when should it reorder, to **keep shelves filled without tying up too much cash?**

##  The answer in 30 seconds

| | Current policy | Improved policy (95% service target) |
|---|---:|---:|
| Regional fill rate | 95.52% | **98.83%** |
| Relevant cost (holding + ordering + shortage, PKR) | 4,988,893 | **981,705** |
| Extra average inventory investment (PKR) | – | +980,517 |

**Relevant cost falls by about 80% and fill rate rises by 3.3 points**, in exchange for about PKR 1M more stock on hand.

**Recommendation:** pilot a reorder-point policy for critical ingredients and regional finished goods, with a cap on working capital. Use the 98% target only for critical items. Qualify backup suppliers, because a supplier disruption drops fill to 88%.

##  Live dashboard

[![Live Streamlit dashboard – click to open](04_Dashboards/Screenshot%202026-11-30%20210457.png)](https://chilimili-inventory-analytics.streamlit.app/)

**[▶ Open the live interactive dashboard](https://chilimili-inventory-analytics.streamlit.app/)** with Inventory Manager, COO and CEO views.

<details>
<summary><b>More dashboard views</b></summary>

### Inventory Manager: one SKU at one site
![Inventory manager view](04_Dashboards/Screenshot%202026-11-30%20210428.png)

### CEO: working capital and policy trade-offs
![CEO view](04_Dashboards/Screenshot%202026-11-30%20210521.png)

</details>

---

##  Scenario results
The policy is tested on the final 364 days, after being set using the first 728 days.

| Scenario | Regional fill | Relevant cost (PKR) |
|---|---:|---:|
| Baseline (current policy) | 95.52% | 4,988,893 |
| **Improved (95% target)** | **98.83%** | **981,705** |
| Service target 98% | 98.91% | 913,807 |
| Service target 90% | 98.49% | 1,184,349 |
| Holding cost +20% | 98.46% | 1,092,101 |
| Demand volatility +25% | 98.55% | 1,147,666 |
| Lead time +30% | 97.31% | 1,738,738 |
| Supplier disruption | 88.12% | 2,639,467 |

**Worked example (glucose syrup at the HUB):** the current reorder point is 258 kg. The calculated one is 649 kg (safety stock 255 kg), and the order quantity rounds up from an EOQ of 1,257 kg to 1,500 kg.

##  Methods & tools
`Bill of materials (BOM)` · `safety stock & reorder point` · `EOQ with MOQ / lot sizes` · `ABC / XYZ classification` · `policy replay simulation` · `sensitivity scenarios`
`Python` (pandas, plotly, Streamlit) · `Excel` (Power Query, PivotTables, slicers) · 26,208 daily SKU-location records · seed 42

##  What's in this folder

| Folder | Contents |
|---|---|
| [`00_BOM/`](00_BOM) | Bill of materials v1.0, material & equipment masters, BOM report |
| [`01-Inventory/`](01-Inventory) | Synthetic daily demand, inventory, orders, production, exceptions, generator & validation |
| [`02_Analytics/`](02_Analytics) | Final Excel workbook, analysis notebook, inventory metrics, Excel–Python reconciliation |
| [`03_Policy/`](03_Policy) | ABC/XYZ, policy notebook, scenario results, reproduction check |
| [`04_Dashboards/`](04_Dashboards) | Excel management dashboards and screenshots |
| [`05_Documentation/`](05_Documentation) | Management recommendation, [KPI catalogue](05_Documentation/KPI_catalogue.md), [ERD](05_Documentation/ERD.md), [assumptions](05_Documentation/Evidence_and_assumptions.md), data dictionary, AI log |
| [`app.py`](app.py) | Streamlit dashboard source |

 ▶️ Run it yourself
```bash
pip install -r requirements.txt
streamlit run app.py                 # local dashboard
```
To rebuild the analysis, run these in order: `00_BOM/generate_bom.py` → `01-Inventory/generate_inventory.ipynb` → `01-Inventory/validate_inventory.py` → `02_Analytics/analyze.ipynb` → `03_Policy/policy.ipynb`.

<details>
<summary><b>Limitations</b></summary>

- Each SKU-location is simulated independently, so linked production and transfer limits aren't enforced.
- Demand is assumed normal and lead times independent. That may not hold during promotions or disruptions.
- The 90-day slow-mover screen is a proxy, not real lot age, expiry or damage.
- The Excel stockout-rate KPI doesn't respond correctly to filters. Use stockout days ÷ observed days instead.
- Results are simulation estimates, not realised company savings.
</details>

---
⬅️ [Milestone 1: Forecasting](../01-Forecasting) · ➡️ [Milestone 3: Network Sourcing](../03-%20Network%20Sourcing) · [Back to portfolio](../README.md)
