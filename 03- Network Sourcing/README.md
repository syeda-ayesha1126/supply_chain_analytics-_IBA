# 🚚 Distribution Network Optimisation — Chili Mili (Milestone 3)

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![PuLP](https://img.shields.io/badge/Solver-PuLP%202.9%20%2B%20CBC-2E7D32)
![Excel](https://img.shields.io/badge/Excel-Solver%20%2B%20Power%20Query-217346?logo=microsoftexcel&logoColor=white)
![Validation](https://img.shields.io/badge/validation-28%2F28%20passed-brightgreen)
![Data](https://img.shields.io/badge/data-synthetic-lightgrey)

**MGT-353 Supply Chain Analytics · IBA Karachi · Instructor: Faisal Jalal**
Company: Ismail Industries Limited (PSX: ISIL) · Product: CandyLand Chili Mili 18 g pouch (FG-CM-018), BOM v1.0

> ⚠️ Illustrative model built from public information and synthetic data. Not company internal data.

---

##  The question
Is the current network (HUB plant → six regional DCs → distributors) the **lowest-cost** way to serve Chili Mili demand, and **when would the answer change?**

## The answer in 30 seconds

| | Baseline | Recommended |
|---|---:|---:|
| Distribution centres | 6 | **3** (KHI + FSD + MUX) |
| Annual cost (PKR) | 13,216,738 | **12,652,892** |
| Cost-to-serve (PKR/pouch) | 7.91 | **7.56** |
| Fixed DC cost (PKR/yr) | 1,428,000 | **732,000** |
| Avg lead time (days) | 1.09 | 1.18 (within service window) |

**Saving: about PKR 564k per year (4.3%).** Most of it comes from closing DCs, not from rerouting. The saving holds in every one of the top-five sensitivity tests (PKR 216k–912k).

**Recommendation:** run a 6-month pilot that consolidates PEW, ISB and LHR flows, keep a KHI back-up site, and don't sign the co-packer retainer unless demand grows about 30%.

[![Interactive dashboard demo – click to open](dashboards/dashboard_demo.gif)](https://syeda-ayesha1126.github.io/supply_chain_analytics-_IBA/03-%20Network%20Sourcing/dashboards/Distribution_Dashboards_interactive.html)

**[▶ Open the live interactive dashboard](https://syeda-ayesha1126.github.io/supply_chain_analytics-_IBA/03-%20Network%20Sourcing/dashboards/Distribution_Dashboards_interactive.html)**

### CEO view
![CEO dashboard](dashboards/dashboard_ceo.png)

<details>
<summary><b>📊 More dashboards (COO, Distribution Manager, Excel views)</b></summary>

### COO
![COO dashboard](dashboards/dashboard_coo.png)

### Distribution Manager
![Distribution manager dashboard](dashboards/dashboard_distribution_manager.png)

### Excel distribution dashboard (slicers)
![Excel dashboard](dashboards/distr.png)

### Excel Solver hand check
![Solver hand check](dashboards/Screenshot%202026-12-06%20161020.png)

</details>

---

##  Models compared

| Plan | Annual cost incl. lost-sales penalty (PKR) | Fill | PKR/pouch | DCs |
|---|---:|---:|---:|---|
| Baseline (as-is rule) | 13,216,738 | 97.0% | 7.906 | all 6 |
| LP-A: all 6 DCs, HUB only | 13,216,738 | 97.0% | 7.906 | all 6 |
| LP-B: all 6 DCs + co-packer | 13,749,551 | 100.0% | 8.264 | all 6 + co-packer |
| **MILP: optimised footprint** | **12,652,892** | 97.0% | **7.557** | **KHI+FSD+MUX** |

- With all six DCs open, the current zone assignment is already optimal (LP-A = baseline).
- The co-packer gets fill to 100% but adds about PKR 533k/yr.
- The runner-up design (KHI+ISB+MUX) costs only PKR 20k/yr more, so the exact Punjab DC choice is sensitive.

## 🛠️ Methods & tools
`Python` · `pandas` · `PuLP / CBC` (LP + MILP) · `Excel Solver` · `Power Query` · `matplotlib`
Full enumeration of DC configurations · scenario & sensitivity analysis · reversal scan · hand-checked solver instance · 28 automated data validations

## What's in this folder

| Folder | Contents |
|---|---|
| [`src/`](src) | Pipeline scripts; every assumption lives in [`config.py`](src/config.py) |
| [`data/`](data) | 10 normalised synthetic CSVs (nodes, lanes, freight rates, demand, shipments…) |
| [`inputs_from_M2/`](inputs_from_M2) | Unchanged upstream files from Milestone 2 (Inventory) |
| [`outputs/`](outputs) | Model results, validation report, sensitivity, hand checks |
| [`excel/`](excel) | Workbook with auditable formulas, Solver model and 3 dashboards |
| [`dashboards/`](dashboards) | PNG exports + interactive HTML |
| [`docs/`](docs) | [Model formulation](docs/Model_formulation.md) · [KPI catalogue](docs/KPI_catalogue.md) · [ERD](docs/ERD_and_grain.md) · [Limitations](docs/Limitations.md) · [Evidence pack](docs/Evidence_pack.md) · [AI-use log](docs/AI_use_and_correction_log.md) |

##  Reproduce
```bash
pip install -r requirements.txt
python src/generate_data.py         # seed 42 -> data/
python src/validate_data.py         # -> outputs/validation_report.*
python src/run_analysis.py          # baseline, LP, MILP, enumeration, scenarios, sensitivity
python src/build_workbook.py        # -> excel/
python src/export_dashboards_png.py
python src/build_docs.py
```

<details>
<summary><b>Grain & units</b></summary>

- `shipments.csv`: one row = one order line on one delivery (18,708 rows). Secondary = DC → distributor in 24-pouch boxes; primary = HUB → DC.
- `demand_monthly.csv`: month × zone, in pouches. 288 pouches = 1 carton = 6.0 kg gross (assumed).
- Finished goods only; raw materials sit in the Milestone 2 BOM/inventory model.
</details>

---
⬅️ [Milestone 2: Inventory](../02-%20Inventory) · [Back to portfolio](../README.md)
