"""Write documentation (README, evidence pack, assumptions register, data dictionary, KPI catalogue, limitations,
independent checks, AI-use log) from executed outputs. Run last: python src/build_docs.py
"""
import json
import pandas as pd
import config as C

DOC = C.ROOT / "docs"; DOC.mkdir(exist_ok=True)
REPO = "https://github.com/syeda-ayesha1126/supply_chain_analytics-_IBA"
mc = pd.read_csv(C.OUT / "model_comparison.csv"); sc = pd.read_csv(C.OUT / "scenario_results.csv"); sn = pd.read_csv(C.OUT / "sensitivity_top5.csv")
vr = pd.read_csv(C.OUT / "validation_report.csv"); en = pd.read_csv(C.OUT / "enumeration_all_configurations.csv")
sh = pd.read_csv(C.DATA / "shipments.csv"); fb = pd.read_csv(C.OUT / "flow_balance_and_cost_reconciliation.csv")
B, R = mc.iloc[0], mc[mc.model.str.startswith("MILP")].iloc[0]
LPB = mc[mc.model.str.startswith("LP-B")].iloc[0]
sec, pri = sh[sh.echelon == "secondary"], sh[sh.echelon == "primary"]
K = dict(base_cost=B.annualised_total_cost_incl_penalty, rec_cost=R.annualised_total_cost_incl_penalty, saving=R.annualised_saving_vs_baseline,
         saving_pct=R.annualised_saving_vs_baseline / B.annualised_total_cost_incl_penalty, rec_dcs=R.open_dcs, fill=R.fill_rate,
         cpu_b=B.cost_per_unit_served, cpu_r=R.cost_per_unit_served, lost=R.lost_sales_units / 2, lpb_extra=-LPB.annualised_saving_vs_baseline,
         sens_min=sn.annual_saving_of_recommended_vs_baseline.min(), sens_max=sn.annual_saving_of_recommended_vs_baseline.max(),
         second=en.iloc[1].open_dcs, second_gap=en.iloc[1].gap_vs_best_24m / 2, sec_ot=sec.on_time.mean(), sec_otif=sec.otif.mean(),
         pri_ot=pri.on_time.mean(), n_ship=len(sh), n_pass=int((vr.result == "PASS").sum()), n_checks=len(vr),
         dcfix_b=B.dc_fixed / 2, dcfix_r=R.dc_fixed / 2, lead_b=B.avg_secondary_lead_days, lead_r=R.avg_secondary_lead_days, repo=REPO)
(C.OUT / "key_numbers.json").write_text(json.dumps({k: (float(v) if not isinstance(v, str) else v) for k, v in K.items()}, indent=1))
f0 = lambda x: f"{x:,.0f}"

# ---------------- README
readme = f"""# Distribution Network Optimisation - Portfolio Milestone 3

**MGT-353 Supply Chain Analytics | IBA Karachi | Instructor: Faisal Jalal**
**Company:** {C.COMPANY} | **Product:** {C.PRODUCT} (same product and BOM v1.0 as Assignment 1 / Milestone 2)
**GitHub:** {REPO} (push this folder as `Milestone3/` before submitting; the URL must also appear in the LMS submission)

> {C.DISCLAIMER}

## Question
Is the as-is network (HUB plant -> six regional DCs -> distributors, each zone served by its regional DC) the lowest-cost way to serve
Chili Mili demand, and when would the answer change?

## Headline (modelled, conditional on stated assumptions)
| Plan | Annual cost incl. lost-sales penalty (PKR) | Fill (capacity) | Cost-to-serve PKR/pouch | DCs |
|---|---:|---:|---:|---|
""" + "\n".join(f"| {r.model} | {f0(r.annualised_total_cost_incl_penalty)} | {r.fill_rate:.1%} | {r.cost_per_unit_served:.3f} | {r.open_dcs}{' + co-packer' if r.copacker_used else ''} |" for r in mc.itertuples()) + f"""

* The MILP keeps **{K['rec_dcs']}** and saves about **PKR {f0(K['saving'])}/yr ({K['saving_pct']:.1%})**, mainly from avoidable DC fixed cost (PKR {f0(K['dcfix_b'])} -> {f0(K['dcfix_r'])}/yr) partly offset by longer secondary hauls (avg lead {K['lead_b']:.2f} -> {K['lead_r']:.2f} days, all inside the service window).
* With all six DCs open, the as-is zone assignment is already the LP optimum (LP-A = baseline): savings come from the footprint, not re-routing.
* Contracting the speculative co-packer removes capacity lost sales (fill 100%) but costs about PKR {f0(K['lpb_extra'])}/yr more at the assumed retainer.
* Across the top-five sensitivity tests the saving stays positive (PKR {f0(K['sens_min'])}-{f0(K['sens_max'])}/yr), but the exact Punjab DC choice changes. Runner-up design {K['second']} costs only PKR {f0(K['second_gap'])}/yr more.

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
All scripts were executed for this submission; validation: {K['n_pass']}/{K['n_checks']} checks passed. Solver: PuLP 2.9 + CBC.

## Grain and units
* `shipments.csv`: one row = one order line on one delivery (secondary: DC -> distributor, multiples of a 24-pouch display box; primary: HUB -> DC, M2 replenishment orders). {K['n_ship']:,} rows.
* `demand_monthly.csv`: month x zone, pouches. Network model: month x lane flows, pouches; 288 pouches = 1 carton = {C.CARTON_GROSS_KG} kg gross (assumed).
* Distribution concerns **finished goods only**; raw materials and machine spares belong to the upstream procurement model (M2 BOM/inventory).

## Validate before submission (team)
1. Re-open each REAL source in the evidence pack and confirm page numbers. 2. Agree or change the ASSUMED values in `src/config.py` and re-run.
3. Re-do the Step 8 hand check on paper. 4. Run Excel Solver on `Solver_LP`. 5. Add native slicers in Excel (instructions on the About sheet).
6. Replace the AI-use log summary with your own prompt export.
"""
(C.ROOT / "README.md").write_text(readme)
(C.ROOT / "requirements.txt").write_text("pandas>=2.0\nnumpy>=1.24\npulp==2.9.0\nopenpyxl>=3.1\nmatplotlib>=3.7\n")

# ---------------- evidence pack + assumptions register
ev = f"""# Public evidence pack

{C.DISCLAIMER}

No confidential company records were used. Sources below were recorded in Milestone 2 and were **not re-opened in this milestone** - verify before marking REAL in the final submission.

| # | Claim used | Source | Tag | Use in model |
|---|---|---|---|---|
| 1 | Ismail Industries owns the CandyLand brand; PSX ticker ISIL | https://ismailindustries.com.pk/companies/candyland | REAL (recheck) | Company/product fit |
| 2 | Chili Mili 12-18 g pouch; 24 pouches/box; 12 boxes/carton; 12-month shelf life | https://ismailindustries.com.pk/wp-content/themes/IIL/assets/pdf/catalogue_export.pdf p.29 | REAL (recheck) | Shipment UOM: box = 24, carton = 288 |
| 3 | 18 g variant listed | https://exhibitor-manual-004.s3.ap-south-1.amazonaws.com/Production/exb_doc/2005/1089/ODT_Product_Catalogue_2023-24.pdf p.12 | REAL (recheck) | Pack size, tonnes conversion |
| 4 | Hub (Balochistan) address on a retailer page | https://zakiasianfoods.de/product/jelly-chillimilli-18-bag/ | INFERRED | HUB as the producing plant (not verified for this SKU) |
| 5 | City coordinates (Karachi, Lahore, ... Peshawar) | Approximate public city-centre coordinates | REAL (approx.) | Distances = haversine x circuity 1.25 |

**Speculative locations:** all six DC sites are M2 regional locations at city-centre coordinates (no actual warehouse verified); the Lahore-region co-packer (CPL) is a hypothetical option.

## What real company data would be needed to validate the decision
Actual plant-to-SKU assignment and line capacity; distributor list and order history; contracted primary and secondary freight tariffs by lane and fuel clause;
3PL/warehouse contracts showing which DC costs are avoidable if one SKU leaves; DC throughput limits; secondary delivery promises by channel;
actual stockouts vs capacity shortfalls; net selling price/contribution margin (to replace the lost-sale penalty proxy); co-packer quotes.
"""
(DOC / "Evidence_pack.md").write_text(ev)
A = [("Pack conversions 24/box, 288/carton", "REAL", "catalogue", "-", "BOM v1.0"),
     ("Carton gross weight", "ASSUMED", f"{C.CARTON_GROSS_KG} kg", "5.7-6.5", "288 x 18.8 g + board"),
     ("Planning horizon", "DERIVED", "Jul-2024..Jun-2026", "-", "last 24 months of M2 data"),
     ("Zone demand", "SYNTHETIC x ASSUMED", "M2 region demand x zone share", "shares +/-5 pts", "no public split"),
     ("Seasonality index", "DERIVED", "month / planning-year mean", "-", "averages 1.0"),
     ("Road distance", "DERIVED", "haversine x 1.25", "1.15-1.40", "circuity assumption"),
     ("Service window", "ASSUMED", "2 days (Quetta 3)", "1-3", "distributor promise"),
     ("Secondary km/day; primary km/day", "ASSUMED", "350; 550", "300-450; 450-650", "lead-time estimate"),
     ("HUB capacity", "DERIVED/ASSUMED", "140,000 pouches/month", "119k-161k (+/-15%)", "M2 max month 137,376"),
     ("HUB variable cost", "DERIVED", f"{C.BOM_POUCH_MATERIAL_COST:.4f} PKR/pouch", "-", "BOM direct materials"),
     ("Co-packer capacity / fee / retainer / minimum", "ASSUMED", "35k; +0.80; 60k/month; 10k/month", "20-50k; 0.5-1.2; 0-90k; 5-15k", "speculative"),
     ("Primary truck rate / capacity", "ASSUMED", "230 PKR/km; 1,000 cartons", "160-300", "no public tariff"),
     ("Secondary truck rate / capacity / min charge", "ASSUMED", "110 PKR/km; 250 cartons; 25 PKR/line", "80-150", "multi-SKU drop allocation"),
     ("Fuel share of freight", "ASSUMED", "45%", "35-55%", "fuel +15% -> freight +6.75%"),
     ("DC fixed cost (avoidable, allocated to SKU)", "ASSUMED", "18-25k PKR/month", "x0.5-x1.5", "3PL space"),
     ("DC handling", "ASSUMED", "0.12-0.13 PKR/pouch", "0.08-0.18", ""),
     ("DC throughput capacity", "ASSUMED", "M2 storage x 4/month", "x3-x6", ""),
     ("Safety stock, lead times, demand SD, EOQ, holding 22%", "DERIVED", "from M2 inventory_metrics", "-", "Step 6 link"),
     ("Lost-sale penalty", "ASSUMED", f"{C.LOST_SALE_PENALTY:.2f} PKR/pouch", "8-12", "M2 unit value + M2 shortage cost"),
     ("Shipment lines, dates, delays, damage", "SYNTHETIC", "seed 42", "-", "generate_data.py"),
     ("Volume discount", "ASSUMED", "8% primary if >=1.2M/yr", "5-12%", "scenario")]
pd.DataFrame(A, columns=["input", "tag", "base", "low_high_range", "rationale"]).to_csv(DOC / "assumptions_register.csv", index=False)

# ---------------- data dictionary
dd = []
for t in ["nodes", "demand_monthly", "supply", "lanes_and_distances", "freight_rates", "dc_costs", "shipments", "inventory_params", "constraints", "scenarios"]:
    df = pd.read_csv(C.DATA / f"{t}.csv")
    for c in df.columns:
        dd.append(dict(table=t, column=c, dtype=str(df[c].dtype), example=str(df[c].dropna().iloc[0]) if df[c].notna().any() else "",
                       null_count=int(df[c].isna().sum())))
pd.DataFrame(dd).to_csv(DOC / "data_dictionary.csv", index=False)
grains = """# ERD and table grain

```
nodes (node_id PK) 1---* lanes_and_distances (lane_id PK; origin FK, destination FK) 1---1 freight_rates (lane_id PK/FK)
nodes[zone] 1---* demand_monthly (month, zone_id)            lanes 1---* shipments (shipment_id PK; lane_id FK)
nodes[plant] 1---1 supply (plant_id)   nodes[dc] 1---1 dc_costs (dc_id)   nodes[dc] 1---1 inventory_params (dc_id, sku)
constraints, scenarios: parameter tables (no FK)      outputs/network_flows_fact: model x month x lane flow
```
| Table | Grain | UOM |
|---|---|---|
| nodes | one plant/DC/zone | capacity pouches/month |
| demand_monthly | month x zone | pouches |
| supply | plant | pouches/month, PKR/pouch |
| lanes_and_distances | origin-destination lane | km, days |
| freight_rates | lane | PKR/pouch, PKR/pouch-km |
| dc_costs | DC | PKR/month, PKR/pouch |
| shipments | order line on a delivery | pouches, PKR |
| inventory_params | DC x SKU | pouches, days |
| network_flows_fact | model x month x lane | pouches, PKR |

Double-counting rule: never merge demand_monthly into shipments row-wise; aggregate shipments to month x zone first.
"""
(DOC / "ERD_and_grain.md").write_text(grains)

kpi = """# KPI catalogue

| KPI | Formula | Grain | Filters / exclusions | Double-counting risk |
|---|---|---|---|---|
| Freight cost per pouch | sum(freight_pkr) / sum(shipped_qty) | lane, zone, month | exclude zero-quantity lines | primary + secondary are separate legs: add, do not average |
| Cost per tonne-km | sum(freight_pkr) / sum(tonnes x road_km) | lane | shipped > 0 | tonnes from pouches x 6 kg/288 |
| On-time % | count(delivered <= promised) / count(delivered) | shipment | open (undelivered) lines excluded | none |
| OTIF % | count(on time AND shipped = ordered) / count(delivered) | shipment | open lines excluded | none |
| Damage rate | sum(damaged) / sum(shipped) | shipment | - | - |
| Fill rate (capacity) | served / unconstrained demand | model x horizon | capacity-only; differs from M2 inventory fill 82.9% | do not mix with OTIF |
| Plant / DC utilisation | throughput / capacity | node x month | - | DC throughput counted once at outbound |
| Total landed cost | production + primary + handling + secondary + DC fixed + co-pack retainer + holding | model | excludes lost-sales penalty | holding re-computed once (pooled) |
| Total cost incl. penalty | landed cost + unmet x penalty | model | penalty is a proxy | - |
| Cost-to-serve | total landed cost / units served | model | - | - |
| Annualised saving | (baseline - plan total incl. penalty) / 2 | model | 24-month horizon | - |
| Safety stock (pooled) | z x sqrt(L x sum_r(share x sigma_r)^2 + sigmaL^2 x mu^2) | DC | from M2 parameters | regions treated as independent |
"""
(DOC / "KPI_catalogue.md").write_text(kpi)

form = f"""# Mathematical formulation

Sets: plants P = {{HUB, CPL}}, DCs K (6), zones Z (12), months M (24). Feasible secondary lanes A = {{(k,z): lead_kz <= service_z}}.

Variables: x_pkm >= 0 plant->DC flow; y_kzm >= 0 DC->zone flow ((k,z) in A); u_zm >= 0 unmet demand; o_k in {{0,1}} DC open; w in {{0,1}} co-packer contracted.

**Transportation LP (Step 4)** - o and w fixed (LP-A: all DCs, w=0; LP-B: all DCs, w=1):
min sum (c^prod_p + c^prim_pk) x_pkm + sum (h_k + c^sec_kz) y_kzm + F_CPL |M| w + pi sum u_zm
s.t. sum_k y_kzm + u_zm = D_zm (demand); sum_p x_pkm = sum_z y_kzm (flow balance); sum_k x_HUB,k,m <= Cap_HUB,m;
MinCommit w <= sum_k x_CPL,k,m <= Cap_CPL w (contract minimum); u_zm <= D_zm r_m with r_m = max(0, 1 - Cap_HUB,m / sum_z D_zm)
(service equity: no zone rationed more than the as-is pro-rata rule).

**Location-allocation MILP (Step 5)** adds binary o_k: + sum_k (f_k + hold_k)|M| o_k in the objective and sum_z y_kzm <= Cap_k o_k.
Delivery-time requirement enforced by restricting y to A. hold_k = (M2 safety stock + M2 EOQ/2) x 1.5534/12 is a linear proxy;
the evaluation then re-computes pooled safety stock exactly (objective vs evaluated difference reported in outputs/flow_balance_and_cost_reconciliation.csv).
Solver: PuLP 2.9 / CBC. All 126 DC-subset x co-packer combinations were also enumerated and the MILP design ranked first.

**Infeasibility reported honestly:** losing KHI is infeasible for every design (Karachi/Hyderabad have no other DC within 2 days);
losing FSD makes the fixed KHI+FSD+MUX design infeasible (re-optimised fallback KHI+ISB+MUX).

Excel Solver: the Solver_LP sheet holds the Step 8 instance (Simplex LP); the full 24-month model has ~4,000 variables, beyond the standard Solver's 200-variable limit, so it is solved in Python.
"""
(DOC / "Model_formulation.md").write_text(form)

lim = f"""# Limitations

* All operational records are synthetic (seed 42); costs and capacities are assumptions; DC sites and the co-packer are speculative.
* Zone shares are assumed; regional demand comes from the M2 synthetic series (1 M1 unit = 1 pouch, an M2 assumption).
* Freight is linear per pouch-km in the optimiser; the per-line minimum charge is only in shipments.csv (secondary freight/pouch 0.22 in shipments vs 0.13 in the model; see outputs/freight_reconciliation_shipments_vs_model.csv). This understates secondary cost in both baseline and optimised plans, slightly favouring longer secondary hauls.
* DC fixed costs are treated as avoidable for this SKU. In a shared multi-SKU DC they are not, and the consolidation saving would disappear (reversal scan: below ~20% of assumed cost the MILP keeps 4-5 DCs).
* Monthly flow balance assumes no stock build at DCs; capacity fill rate (97%) is not comparable with the M2 inventory-policy fill rate (82.9%).
* Lost-sale penalty is a proxy (no net price data). Capex, closure/one-off costs and labour impacts are not modelled.
* Primary on-time of {K['pri_ot']:.0%} is inherited from M2 synthetic replenishment orders (promised = order + 3 days); it reflects M2 assumptions, not real carriers.
* Single SKU: real DCs are justified by the whole portfolio; this model cannot decide a company-wide footprint.
"""
(DOC / "Limitations.md").write_text(lim)

# independent checks
hc = pd.read_csv(C.OUT / "hand_check_solution.csv")
lane = pd.read_csv(C.DATA / "lanes_and_distances.csv").set_index("lane_id"); frt = pd.read_csv(C.DATA / "freight_rates.csv").set_index("lane_id")
km = lane.at["P-HUB-LHR", "road_km"]; unit = frt.at["P-HUB-LHR", "pkr_per_unit"] + frt.at["P-HUB-LHR", "pkr_per_unit_km"] * km
ic = pd.DataFrame([
    dict(check="1. Primary unit freight HUB->LHR", method=f"0.02 + (230/1000/288) x {km:.1f} km", independent_value=round(0.02 + 230 / 1000 / 288 * km, 6),
         model_value=round(unit, 6)),
    dict(check="2. Baseline DC fixed cost 24 months", method="(25+22+18+18+18+18)k x 24", independent_value=119000 * 24, model_value=float(B.dc_fixed)),
    dict(check="3. Step 8 instance objective", method="hand ranking of path costs (outputs/hand_check.md)",
         independent_value=round(float((hc.hand_alloc * hc.path_unit_cost).sum() + hc.hand_unmet.sum() * C.LOST_SALE_PENALTY), 2),
         model_value=round(float((hc.pulp_alloc * hc.path_unit_cost).sum() + (hc.demand - hc.pulp_alloc).sum() * C.LOST_SALE_PENALTY), 2)),
    dict(check="4. Baseline pooled safety stock = sum of M2 DC safety stocks", method="sum M2 Safety stock (6 DCs)",
         independent_value=round(float(pd.read_csv(C.DATA / 'inventory_params.csv').safety_stock.sum()), 2), model_value=round(float(B.safety_stock_units), 2))])
ic["difference"] = ic.independent_value - ic.model_value
ic.to_csv(DOC / "independent_checks.csv", index=False)

ai = """# AI-use and correction log

This milestone was built with an AI assistant (Claude) from the team's Milestone 2 files and the Milestone 3 brief. The assistant wrote and executed
all Python in this folder. Summary of the work and the corrections made during execution (not a verbatim transcript - attach your own prompt export):

| Stage | AI contribution | Error found / correction |
|---|---|---|
| Scope | Re-used ISIL / Chili Mili / BOM v1.0, M2 regions as candidate DCs, 12 zones | Kept M2 demand volumes (no new product definition); HUB rows in M2 excluded as internal transfers |
| Volume realism | Shipment grain = order line in 24-pouch boxes | M2 volume (~1.6M pouches/yr) is too small for 15k full-carton shipments; grain documented instead of inflating demand |
| Freight | Linear per pouch-km rates | Initial PKR 150 min charge made Karachi freight ~1 PKR/pouch; reduced to PKR 25/line allocated drop minimum |
| Solver | PuLP 4.x API failed (`LpVariable.dicts` missing) | Pinned pulp==2.9.0 |
| Penalty | M2 shortage cost 2.12 as lost-sale cost | Made serving never worthwhile (path cost ~7 PKR > 2.12); penalty set to unit value + shortage cost = 9.18, range 8-12 |
| Sensitivity | Penalty low = 0.7x | 6.43 < path cost -> model served nothing; range changed to 8-12 |
| MILP service | Cost-minimising rationing put all shortages on Peshawar | Added service-equity constraint (no zone rationed beyond as-is pro-rata) |
| Scenarios | KHI closure crashed baseline rule | Rule now reports zones with no feasible DC as unmet; MILP infeasibility reported, not hidden |
| Co-packer lever | Sensitivity scaled only the per-pouch fee | Added retainer lever, which is what actually decides the co-packer |
| Workbook | Excel formulas recalculated in LibreOffice, 0 errors; Excel vs Python baseline difference = 0 | Native slicers/Power Query cannot be written programmatically: dropdown filters + M scripts provided |

Students must still: verify sources, re-do the hand check, run Solver, add slicers, and confirm every assumption.
"""
(DOC / "AI_use_and_correction_log.md").write_text(ai)
print("docs written"); print(json.dumps({k: v for k, v in K.items() if k != "repo"}, default=float, indent=0)[:900])
