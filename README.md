<p align="center">
  <img src="assets/supply_chain_banner.png" alt="Supply Chain Analytics banner" width="100%">
</p>

<h1 align="center">Supply Chain Analytics Portfolio</h1>

<p align="center">
  <b>Syeda Ayesha</b> · MGT-353 Supply Chain Analytics · IBA Karachi · Fall 2026<br>
  Instructor: Faisal Jalal
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-pandas%20%7C%20PuLP%20%7C%20plotly-3776AB?logo=python&logoColor=white">
  <img src="https://img.shields.io/badge/Excel-Solver%20%7C%20Power%20Query-217346?logo=microsoftexcel&logoColor=white">
  <img src="https://img.shields.io/badge/Streamlit-live%20dashboard-FF4B4B?logo=streamlit&logoColor=white">
  <img src="https://img.shields.io/badge/data-synthetic%20%2B%20public-lightgrey">
</p>

---

## 👋 About this portfolio
Over one semester, I followed a single real product, **CandyLand Chili Mili** (an 18 g snack pouch made by **Ismail Industries Limited**, PSX: ISIL), through every stage of the supply chain: how much to make, how much to stock, and how to move it to customers.

Each milestone builds on the previous one, so the forecast from Milestone 1 drives the inventory model in Milestone 2, which feeds the distribution network in Milestone 3.

> ⚠️ All models use synthetic data calibrated to public information. None of it is company internal data.

## 🗺️ Milestones at a glance

| # | Milestone | Business question | Key result | Explore |
|:-:|---|---|---|---|
| 1 | [**Demand Forecasting**](01-Forecasting) | How much demand should we plan for the next 12 weeks? | Plan **414,504 units**; commit 80% now, keep 20% flexible. Best model WAPE **6.98%** | [Dashboard](01-Forecasting/MGT353_Forecasting_M1_Ayesha_IsmailIndustries-Dashboard.html) |
| 2 | [**Inventory Management**](02-%20Inventory) | How much stock should we hold, and when should we reorder? | Fill rate **95.5% → 98.8%**, relevant cost **down about 80%** | [🔴 Live app](https://chilimili-inventory-analytics.streamlit.app/) |
| 3 | [**Distribution Network**](03-%20Network%20Sourcing) | Is the current 6-DC network the cheapest way to serve demand? | Keep **3 of 6 DCs**, save **PKR 564k/yr (4.3%)** | [🔴 Live dashboard](https://syeda-ayesha1126.github.io/supply_chain_analytics-_IBA/03-%20Network%20Sourcing/dashboards/Distribution_Dashboards_interactive.html) |
| 4 | [Risk & ESG](04-%20Risk-ESG) | *Coming soon* | | |
| 5 | [Capstone](05-%20Capstone) | *Coming soon* | | |

```
 Forecast demand  ──▶  Set inventory policy  ──▶  Design distribution network  ──▶  Risk & ESG  ──▶  Capstone
   (Milestone 1)          (Milestone 2)               (Milestone 3)                (M4)          (M5)
```

##  Highlights

<table>
<tr>
<td width="50%" valign="top">

**Inventory dashboard (Streamlit)**
[![Inventory dashboard](02-%20Inventory/04_Dashboards/Screenshot%202026-11-30%20210457.png)](https://chilimili-inventory-analytics.streamlit.app/)
Separate views for the Inventory Manager, COO and CEO

</td>
<td width="50%" valign="top">

**Distribution network dashboard**
[![Network dashboard](03-%20Network%20Sourcing/dashboards/dashboard_demo.gif.gif)](https://syeda-ayesha1126.github.io/supply_chain_analytics-_IBA/03-%20Network%20Sourcing/dashboards/Distribution_Dashboards_interactive.html)
MILP optimisation of the DC footprint, with sensitivity analysis

</td>
</tr>
</table>

## 🛠️ Skills demonstrated

| Area | Techniques |
|---|---|
| **Forecasting** | Naive, moving average and exponential smoothing; regression drivers; holdout validation (WAPE, MAPE, tracking signal) |
| **Inventory** | Bill of materials, safety stock, reorder point, EOQ, ABC/XYZ, policy simulation, scenario testing |
| **Network design** | Linear programming (LP) and mixed-integer programming (MILP), cost-to-serve, sensitivity analysis |
| **Tools** | Python (pandas, PuLP, plotly, Streamlit), Excel (Solver, Power Query, PivotTables), GitHub Pages |
| **Good practice** | Reproducible scripts (seed 42), automated validation checks, hand-checked solver results, documented assumptions & AI-use logs |

##  Other work in this repo

| Folder | What's inside |
|---|---|
| [`Assignments/`](Assignments) | Ismail Industries financial ratio analysis and annual report review |
| [`Team_procuremet/`](Team_procuremet) | Team procurement analytics, with the Excel results verified in Python |
| [`Data/`](Data) | Synthetic datasets used across the course |
| [`00- Initial Working/`](00-%20Initial%20Working%20) | Early exploratory notebook |

## ▶️ Run it locally
```bash
git clone https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA.git
cd supply_chain_analytics-_IBA
pip install -r requirements.txt
streamlit run "02- Inventory/app.py"     # inventory dashboard
```
Each milestone folder has its own README with full reproduction steps.

---
<p align="center"><i>Built for MGT-353 at IBA Karachi. Feedback welcome!</i></p>
