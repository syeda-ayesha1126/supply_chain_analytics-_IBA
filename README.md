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

##  About this portfolio
Over one semester, I followed a single real product, **CandyLand Chili Mili** (an 18 g snack pouch made by **Ismail Industries Limited**, PSX: ISIL), through every stage of the supply chain: how much to make, how much to stock, and how to move it to customers.

Each milestone builds on the previous one: the forecast from Milestone 1 drives the inventory model in Milestone 2, which feeds the distribution network in Milestone 3 and the procurement system in Milestone 4. The **capstone Control Tower** brings all of them together in one decision-support app.

**Capstone business problem.** Customers are served (100% fill rate),but in our synthetic model the factory completes only about 80% of its production plan, mostly on days held back by material shortages, suppliers deliver on time and in full only 84.8% of the time, and 209 open purchase orders are long overdue. *Which decisions restore reliable supply at the lowest working capital, and what are they worth?*

> ⚠️ All models use synthetic data calibrated to public information. None of it is company internal data. The only real figures are published facts from the Ismail Industries Annual Report 2025, each tagged **REAL** with its page number in [`Data/Real Data/IIL_Annual_Report_2025_facts.csv`](Data/Real%20Data/IIL_Annual_Report_2025_facts.csv).

##  Milestones at a glance

| # | Milestone | Business question | Key result | Explore |
|:-:|---|---|---|---|
| 1 | [**Demand Forecasting**](01-Forecasting) | How much demand should we plan for the next 12 weeks? | Plan **414,504 units**; commit 80% now, keep 20% flexible. Best model WAPE **6.98%** | [Dashboard](01-Forecasting/MGT353_Forecasting_M1_Ayesha_IsmailIndustries-Dashboard.html) |
| 2 | [**Inventory Management**](02-%20Inventory) | How much stock should we hold, and when should we reorder? | Fill rate **95.5% → 98.8%**, relevant cost **down about 80%** | [🔴 Live app](https://chilimili-inventory-analytics.streamlit.app/) |
| 3 | [**Distribution Network**](03-%20Network%20Sourcing) | Is the current 6-DC network the cheapest way to serve demand? | Keep **3 of 6 DCs**, save **PKR 564k/yr (4.3%)** | [🔴 Live dashboard](https://syeda-ayesha1126.github.io/supply_chain_analytics-_IBA/03-%20Network%20Sourcing/dashboards/Distribution_Dashboards_interactive.html) |
| 4 | [**Procurement Analytics**](Milestone%204/Chili_Mili_Milestone4) | Where is procure-to-pay losing time, money and reliability? | OTIF **84.8%**, PKR **7.38m** off-contract spend, **111/111** validation checks pass | [Folder](Milestone%204/Chili_Mili_Milestone4) |
| 5 | [**Risk & ESG**](04-%20Risk-ESG) | What are the main supply risks, and what does the supply chain cost the environment? | Cheapest network adds **+1.6% freight CO₂e**; 1.43 t plastic film/yr; 9-risk register | [Notebook](04-%20Risk-ESG/01_Risk_ESG_Indicators.ipynb) |
| 6 | [**Capstone: Control Tower**](05-%20Capstone) | What should management do now? | 4 dashboards, 5 live scenarios, ≤7 priority actions; ML tested honestly | [🔴 Live app](https://syeda-ayesha1126-supply-chai-05-capstonecontrol-towerapp-np6cd9.streamlit.app/) |

```
 Forecast demand ──▶ Inventory policy ──▶ Network design ──▶ Procurement (BOM → POs) ──▶ Risk & ESG ──▶ Control Tower
   (Milestone 1)       (Milestone 2)       (Milestone 3)        (Milestone 4)              (ESG)        (Capstone)
```
The chain is checked in [`05- Capstone/integration/01_Golden_Thread.ipynb`](05-%20Capstone/integration/01_Golden_Thread.ipynb): annual demand agrees within 1–2% across all milestones, and PO quantities match BOM requirements for all 17 materials.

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

## 🤖 AI assistance disclosure
AI tools (including Claude) were used to help write and debug code, structure notebooks, review calculations and draft documentation. Every model, number and recommendation was checked against the underlying data, and I can explain and reproduce each step. AI-use logs for each milestone are in the milestone folders. Data generation used fixed seeds (42) so results are reproducible.

## 👥 Contributions
| Name | Contribution |
|---|---|
| Syeda Ayesha | problem framing, data generation and validation, forecasting (M1), inventory policy and BOM (M2), network MILP (M3), procurement analytics (M4), Risk & ESG, ML model comparison, Control Tower dashboard, documentation. AI-assisted code was reviewed and verified by me |

## ▶️ Run it locally
```bash
git clone https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA.git
cd supply_chain_analytics-_IBA
pip install -r requirements.txt
streamlit run "05- Capstone/control_tower/app.py"   # capstone Control Tower
streamlit run "02- Inventory/app.py"                # inventory dashboard
pip install -r requirements-notebooks.txt           # extra packages to re-run the notebooks
```
Each milestone folder has its own README with full reproduction steps.

---
<p align="center"><i>Built for MGT-353 at IBA Karachi. Feedback welcome!</i></p>
