# Distribution Network Optimisation - Portfolio Milestone 3

**MGT-353 Supply Chain Analytics | IBA Karachi | Instructor: Faisal Jalal**
**Company:** Ismail Industries Limited (PSX: ISIL) | **Product:** CandyLand Chili Mili 18 g pouch (FG-CM-018), BOM v1.0 (same product and BOM v1.0 as Assignment 1 / Milestone 2)
**GitHub:** https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA 
> Illustrative model built from public information and synthetic data. Not company internal data.

## Question
Is the as-is network (HUB plant -> six regional DCs -> distributors, each zone served by its regional DC) the lowest-cost way to serve
Chili Mili demand, and when would the answer change?

## Headline (modelled, conditional on stated assumptions)
| Plan | Annual cost incl. lost-sales penalty (PKR) | Fill (capacity) | Cost-to-serve PKR/pouch | DCs |
|---|---:|---:|---:|---|
| Baseline (as-is rule) | 13,216,738 | 97.0% | 7.906 | KHI+LHR+ISB+FSD+MUX+PEW |
| LP-A: all 6 DCs, HUB only | 13,216,738 | 97.0% | 7.906 | KHI+LHR+ISB+FSD+MUX+PEW |
| LP-B: all 6 DCs, HUB + co-packer contracted | 13,749,551 | 100.0% | 8.264 | KHI+LHR+ISB+FSD+MUX+PEW + co-packer |
| MILP: optimised DCs and co-packer decision | 12,652,892 | 97.0% | 7.557 | KHI+FSD+MUX |

* The MILP keeps **KHI+FSD+MUX** and saves about **PKR 563,847/yr (4.3%)**, mainly from avoidable DC fixed cost (PKR 1,428,000 -> 732,000/yr) partly offset by longer secondary hauls (avg lead 1.09 -> 1.18 days, all inside the service window).
* With all six DCs open, the as-is zone assignment is already the LP optimum (LP-A = baseline): savings come from the footprint, not re-routing.
* Contracting the speculative co-packer removes capacity lost sales (fill 100%) but costs about PKR 532,812/yr more at the assumed retainer.
* Across the top-five sensitivity tests the saving stays positive (PKR 215,847-911,847/yr), but the exact Punjab DC choice changes. Runner-up design KHI+ISB+MUX costs only PKR 20,349/yr more.

## Folder structure
| Folder | Contents |
|---|---|
| `inputs_from_M2/` | Unchanged copies of the Milestone 2 files used as upstream inputs (demand, replenishment orders, inventory metrics, BOM) |
| `src/` | `config.py` (all assumptions), `generate_data.py`, `validate_data.py`, `network_model.py`, `run_analysis.py`, `build_workbook.py`, `export_dashboards_png.py`, `build_docs.py`, `make_zip.py` |
| `data/` | 10 normalised synthetic CSVs (nodes, demand_monthly, supply, lanes_and_distances, freight_rates, dc_costs, shipments, inventory_params, constraints, scenarios) |
| `outputs/` | Validation report, model comparison, flows fact table, lane allocation, utilisation, enumeration, scenarios, sensitivity, reversal scan, hand check, reconciliations |
| `excel/` | `Distribution_Network_Analytics.xlsx` (data, auditable baseline formulas, Solver model, 3 dashboards) and Power Query M scripts |
| `dashboards/` | PNG exports of the three dashboards (Python-rendered) |
| `docs/` | Evidence pack, assumptions register, data dictionary, ERD, KPI catalogue, model formulation, limitations, independent checks, AI-use log, management recommendation |

## Reproduce
```
pip install -r requirements.txt
python src/generate_data.py      # seed 42 -> data/
python src/validate_data.py      # -> outputs/validation_report.*
python src/run_analysis.py       # baseline, LP, MILP, enumeration, scenarios, sensitivity, hand check
python src/build_workbook.py     # -> excel/ (open in desktop Excel; formulas recalculate)
python src/export_dashboards_png.py
python src/build_docs.py
python src/make_zip.py
```
All scripts were executed for this submission; validation: 28/28 checks passed. Solver: PuLP 2.9 + CBC.

## Grain and units
* `shipments.csv`: one row = one order line on one delivery (secondary: DC -> distributor, multiples of a 24-pouch display box; primary: HUB -> DC, M2 replenishment orders). 18,708 rows.
* `demand_monthly.csv`: month x zone, pouches. Network model: month x lane flows, pouches; 288 pouches = 1 carton = 6.0 kg gross (assumed).
* Distribution concerns **finished goods only**; raw materials and machine spares belong to the upstream procurement model (M2 BOM/inventory).

