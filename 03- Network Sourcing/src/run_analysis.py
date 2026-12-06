"""Steps 3-8 - baseline, transportation LP, location-allocation MILP, enumeration check, scenarios,
sensitivity, hand-check instance, flow-balance and cost reconciliation. Writes outputs/*.csv.
Run: python src/run_analysis.py
"""
import itertools
import numpy as np
import pandas as pd
import pulp
import config as C
import network_model as N

T = N.load(); C.OUT.mkdir(exist_ok=True)
pd.set_option("display.width", 220)
YEARS = 2.0  # 24-month horizon -> annualise by /2


def save(df, name):
    df.to_csv(C.OUT / name, index=False); print(f"wrote outputs/{name} ({len(df)} rows)")


# ---------------- Steps 3-5: models
models = {
    "Baseline (as-is rule)": N.baseline(T),
    "LP-A: all 6 DCs, HUB only": N.optimise(T, dc_mode="all", cpl_mode="off", model="LP-A: all 6 DCs, HUB only"),
    "LP-B: all 6 DCs, HUB + co-packer contracted": N.optimise(T, dc_mode="all", cpl_mode="on", model="LP-B: all 6 DCs, HUB + co-packer contracted"),
    "MILP: optimised DCs and co-packer decision": N.optimise(T, dc_mode="free", cpl_mode="free", model="MILP: optimised DCs and co-packer decision"),
}
summ = pd.DataFrame([r["summary"] for r in models.values()])
base_cost = summ.loc[0, "total_cost_incl_penalty"]
summ["saving_vs_baseline_24m"] = base_cost - summ.total_cost_incl_penalty
summ["annualised_saving_vs_baseline"] = summ.saving_vs_baseline_24m / YEARS
summ["annualised_total_cost_incl_penalty"] = summ.total_cost_incl_penalty / YEARS
save(summ, "model_comparison.csv")
REC = models["MILP: optimised DCs and co-packer decision"]
rec_open = REC["summary"]["open_dcs"].split("+"); rec_cpl = REC["summary"]["copacker_used"]
print("Recommended design:", rec_open, "co-packer:", rec_cpl)

# ---------------- lane allocation, utilisation, flow balance, cost reconciliation
flows = []
for name, r in models.items():
    I = r["I"]
    for df, ech in [(r["primary"], "primary"), (r["secondary"], "secondary")]:
        d = df.copy(); d["echelon"] = ech; d["model"] = name
        if ech == "primary":
            d["unit_freight"] = [I["prim"][(a, b)] for a, b in zip(d.origin, d.destination)]
            d["road_km"] = [I["kmp"][(a, b)] for a, b in zip(d.origin, d.destination)]
            d["lead_days"] = np.nan
        else:
            d["unit_freight"] = [I["sec"][(a, b)] for a, b in zip(d.origin, d.destination)]
            d["road_km"] = [I["km"][(a, b)] for a, b in zip(d.origin, d.destination)]
            d["lead_days"] = [I["lead"][(a, b)] for a, b in zip(d.origin, d.destination)]
        d["freight_pkr"] = d.qty * d.unit_freight; d["tonnes"] = d.qty * C.TONNES_PER_POUCH; d["tonne_km"] = d.tonnes * d.road_km
        flows.append(d[d.qty > 1e-9].drop(columns=[c for c in ["unmet"] if c in d]))  # zero-flow rows only carry unmet demand
flows = pd.concat(flows, ignore_index=True)
save(flows, "network_flows_fact.csv")
lane = flows.groupby(["model", "echelon", "origin", "destination"]).agg(qty_24m=("qty", "sum"), freight_24m=("freight_pkr", "sum"),
                                                                        road_km=("road_km", "first"), lead_days=("lead_days", "first")).reset_index()
lane["annual_qty"] = lane.qty_24m / YEARS; lane["freight_per_unit"] = lane.freight_24m / lane.qty_24m
lane["cost_per_tonne_km"] = lane.freight_24m / (lane.qty_24m * C.TONNES_PER_POUCH * lane.road_km)
save(lane, "lane_allocation.csv")

util = []
for name, r in models.items():
    I = r["I"]
    for m in I["months"]:
        p = r["primary"][r["primary"].month == m]; s = r["secondary"][r["secondary"].month == m]
        for pl in I["plants"]:
            q = p[p.origin == pl].qty.sum(); cap = I["cap"][(pl, m)]
            util.append(dict(model=name, month=m, node=pl, node_type="plant", throughput=q, capacity=cap, utilisation=q / cap if cap else np.nan))
        for k in I["dcs"]:
            q = s[s.origin == k].qty.sum()
            util.append(dict(model=name, month=m, node=k, node_type="dc", throughput=q, capacity=I["dccap"][k], utilisation=q / I["dccap"][k]))
util = pd.DataFrame(util); save(util, "utilisation_monthly.csv")

chk = []
for name, r in models.items():
    I = r["I"]; p = r["primary"]; s = r["secondary"]
    inb = p.groupby(["month", "destination"]).qty.sum(); outb = s.groupby(["month", "origin"]).qty.sum()
    bal = (inb.reindex(outb.index.union(inb.index)).fillna(0) - outb.reindex(outb.index.union(inb.index)).fillna(0)).abs().max()
    served = s.groupby(["month", "destination"]).qty.sum(); un = s.groupby(["month", "destination"]).unmet.first()
    dem = pd.Series(I["D"]); dem.index = dem.index.swaplevel()
    dgap = ((served.reindex(dem.index).fillna(0) + un.reindex(dem.index).fillna(0)) - dem).abs().max()
    capv = util[(util.model == name)].eval("throughput - capacity").max()
    sm = r["summary"]; comp = ["production", "primary_freight", "handling", "secondary_freight", "dc_fixed", "copack_contract", "inventory_holding"]
    recon = abs(sum(sm[c] for c in comp) - sm["total_landed_cost"])
    chk.append(dict(model=name, max_dc_flow_imbalance=bal, max_demand_balance_gap=dgap, max_capacity_excess=capv,
                    component_sum_minus_total=recon, solver_objective=sm.get("solver_objective", np.nan),
                    evaluated_total_incl_penalty=sm["total_cost_incl_penalty"],
                    objective_minus_evaluated=(sm.get("solver_objective", np.nan) - sm["total_cost_incl_penalty"]),
                    note="Solver uses M2 per-DC holding cost as a linear proxy; evaluation re-computes pooled safety stock and EOQ cycle stock"))
chk = pd.DataFrame(chk); save(chk, "flow_balance_and_cost_reconciliation.csv")

# reconcile modelled baseline freight with simulated shipment freight
sh = pd.read_csv(C.DATA / "shipments.csv")
fr = sh.groupby("echelon").agg(shipments=("shipment_id", "count"), shipped=("shipped_qty_pouches", "sum"), freight=("freight_pkr", "sum")).reset_index()
b = models["Baseline (as-is rule)"]["summary"]
fr["model_freight_baseline_unconstrained_capacity_rationed"] = fr.echelon.map({"primary": b["primary_freight"], "secondary": b["secondary_freight"]})
fr["model_volume"] = fr.echelon.map({"primary": models["Baseline (as-is rule)"]["primary"].qty.sum(), "secondary": models["Baseline (as-is rule)"]["secondary"].qty.sum()})
fr["shipments_freight_per_unit"] = fr.freight / fr.shipped; fr["model_freight_per_unit"] = fr.model_freight_baseline_unconstrained_capacity_rationed / fr.model_volume
save(fr, "freight_reconciliation_shipments_vs_model.csv")

# ---------------- enumeration of all DC subsets x co-packer (checks MILP against exact pooled inventory cost)
I0 = REC["I"]; enum = []
for kset in range(1, 7):
    for combo in itertools.combinations(I0["dcs"], kset):
        for cpl in ["off", "on"]:
            r = N.optimise(T, dc_mode="fixed", fixed_open=list(combo), cpl_mode=cpl, model="enum")
            if r["status"] != "Optimal":
                enum.append(dict(open_dcs="+".join(combo), copacker=cpl, status=r["status"])); continue
            s = r["summary"]
            enum.append(dict(open_dcs="+".join(combo), copacker=cpl, status="Optimal", n_dcs=kset, total_cost_incl_penalty=s["total_cost_incl_penalty"],
                             total_landed_cost=s["total_landed_cost"], lost_sales_units=s["lost_sales_units"], fill_rate=s["fill_rate"]))
enum = pd.DataFrame(enum).sort_values("total_cost_incl_penalty").reset_index(drop=True)
enum["rank"] = enum.index + 1; enum["gap_vs_best_24m"] = enum.total_cost_incl_penalty - enum.total_cost_incl_penalty.min()
save(enum, "enumeration_all_configurations.csv")
print(enum.head(8).to_string())

# ---------------- Step 7: scenarios
S = pd.read_csv(C.DATA / "scenarios.csv")
assert "FSD" in rec_open, "Scenario S4 assumes FSD is in the recommended design - update scenarios.csv"
scen_params = {
    "S0": N.Params(label="S0"),
    "S1": N.Params(freight_mult=1 + C.FUEL_SHARE_OF_FREIGHT * 0.15, label="S1"),
    "S2": N.Params(demand_mult=1.20, label="S2"),
    "S3": N.Params(hub_outage_months=("2025-08",), label="S3"),
    "S4": N.Params(closed_dcs=("FSD",), label="S4"),
    "S5": N.Params(primary_discount=C.VOLUME_DISCOUNT["rate"], label="S5"),
    "S4b": N.Params(closed_dcs=("KHI",), label="S4b"),
}
names = dict(zip(S.scenario_id, S.name)); names["S4b"] = "KHI unavailable (extra test)"
sc = []
for sid, P in scen_params.items():
    b = N.baseline(T, P)["summary"]
    fixed_open = [k for k in rec_open if k not in P.closed_dcs]
    fx = N.optimise(T, P, dc_mode="fixed", fixed_open=fixed_open, cpl_mode="on" if rec_cpl else "off", model="fixed")["summary"]
    ro = N.optimise(T, P, dc_mode="free", cpl_mode="free", model="reopt")["summary"]
    for lab, s in [("Baseline (as-is rule)", b), ("Recommended design, flows re-optimised", fx), ("Fully re-optimised MILP", ro)]:
        if s.get("status", "Optimal") != "Optimal":   # report infeasibility honestly instead of hiding it
            sc.append(dict(scenario_id=sid, scenario=names[sid], plan=lab, status=s["status"],
                           note="No feasible plan: some zones cannot be reached within the service window from the available DCs"))
            continue
        sc.append(dict(scenario_id=sid, scenario=names[sid], plan=lab, status="Optimal", total_cost_incl_penalty=s["total_cost_incl_penalty"],
                       total_landed_cost=s["total_landed_cost"], lost_sales_units=s["lost_sales_units"], fill_rate=s["fill_rate"],
                       cost_per_unit_served=s["cost_per_unit_served"], avg_secondary_lead_days=s["avg_secondary_lead_days"],
                       open_dcs=s["open_dcs"], copacker_used=s["copacker_used"]))
sc = pd.DataFrame(sc)
bc = sc[sc.plan == "Baseline (as-is rule)"].set_index("scenario_id").total_cost_incl_penalty
sc["saving_vs_scenario_baseline_annual"] = (sc.scenario_id.map(bc) - sc.total_cost_incl_penalty) / YEARS
save(sc, "scenario_results.csv")
print(sc[["scenario_id", "plan", "total_cost_incl_penalty", "fill_rate", "open_dcs", "copacker_used", "saving_vs_scenario_baseline_annual"]].to_string())

# ---------------- top-five assumption sensitivity
sens_def = [("DC fixed cost (allocated, avoidable)", "dc_fixed_mult", 0.5, 1.5),
            ("Primary freight rate", "primary_rate_mult", 0.7, 1.3),
            ("Co-packer retainer", "cpl_retainer_mult", 0.0, 1.5),
            ("HUB dispatch capacity", "hub_cap_mult", 0.85, 1.15),
            ("Lost-sale penalty", "penalty", 8.0, 12.0)]
sens = []
for lab, attr, lo, hi in sens_def:
    for lvl, v in [("low", lo), ("high", hi)]:
        P = N.Params(**{attr: v})
        b = N.baseline(T, P)["summary"]; ro = N.optimise(T, P, model="sens")["summary"]
        fx = N.optimise(T, P, dc_mode="fixed", fixed_open=rec_open, cpl_mode="on" if rec_cpl else "off", model="fx")["summary"]
        assert ro.get("status") == "Optimal" and fx.get("status") == "Optimal", (lab, lvl)
        sens.append(dict(assumption=lab, parameter=attr, level=lvl, value=v, baseline_cost=b["total_cost_incl_penalty"],
                         reopt_cost=ro["total_cost_incl_penalty"], recommended_design_cost=fx["total_cost_incl_penalty"],
                         annual_saving_of_recommended_vs_baseline=(b["total_cost_incl_penalty"] - fx["total_cost_incl_penalty"]) / YEARS,
                         reopt_open_dcs=ro["open_dcs"], reopt_copacker=ro["copacker_used"],
                         design_changes=int(ro["open_dcs"] != "+".join(rec_open) or ro["copacker_used"] != rec_cpl)))
sens = pd.DataFrame(sens); save(sens, "sensitivity_top5.csv")
print(sens[["assumption", "level", "annual_saving_of_recommended_vs_baseline", "reopt_open_dcs", "reopt_copacker", "design_changes"]].to_string())

# break-even scans for reversal
scan = []
for mult in [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]:
    P = N.Params(dc_fixed_mult=mult); ro = N.optimise(T, P, model="scan")["summary"]
    scan.append(dict(lever="dc_fixed_mult", value=mult, open_dcs=ro["open_dcs"], copacker=ro["copacker_used"], cost=ro["total_cost_incl_penalty"]))
for ret in [1.0, 0.5, 0.0]:
    for pen in [C.LOST_SALE_PENALTY, 12.0, 15.0]:
        P = N.Params(cpl_retainer_mult=ret, penalty=pen); ro = N.optimise(T, P, model="scan")["summary"]
        scan.append(dict(lever=f"cpl_retainer_mult={ret}; penalty", value=pen, open_dcs=ro["open_dcs"], copacker=ro["copacker_used"], cost=ro["total_cost_incl_penalty"]))
for dm in [1.0, 1.1, 1.2, 1.3]:
    P = N.Params(demand_mult=dm); ro = N.optimise(T, P, model="scan")["summary"]
    scan.append(dict(lever="demand_mult", value=dm, open_dcs=ro["open_dcs"], copacker=ro["copacker_used"], cost=ro["total_cost_incl_penalty"]))
save(pd.DataFrame(scan), "reversal_scan.csv")
print(pd.DataFrame(scan).to_string())

# ---------------- Step 8: small hand-checkable instance
m = "2025-08"; I = REC["I"]; zones = ["Z03", "Z04", "Z10"]; dcs = ["KHI", "MUX"]; cap = 20000
dem = {z: round(I["D"][(z, m)]) for z in zones}
rows = []
for z in zones:
    for k in dcs:
        if not I["feas"][(k, z)]:
            continue
        uc = I["var"]["HUB"] + I["prim"][("HUB", k)] + I["hand"][k] + I["sec"][(k, z)]
        rows.append(dict(zone=z, dc=k, production=I["var"]["HUB"], primary=I["prim"][("HUB", k)], handling=I["hand"][k],
                         secondary=I["sec"][(k, z)], path_unit_cost=uc, demand=dem[z]))
hc = pd.DataFrame(rows)
best = hc.loc[hc.groupby("zone").path_unit_cost.idxmin()].sort_values("path_unit_cost")
remaining = cap; alloc = []
for r in best.itertuples():           # same penalty everywhere -> ration the zone with the dearest path
    q = min(r.demand, remaining); remaining -= q; alloc.append(q)
best["hand_alloc"] = alloc; best["hand_unmet"] = best.demand - best.hand_alloc
hand_cost = (best.hand_alloc * best.path_unit_cost).sum() + best.hand_unmet.sum() * I["penalty"]
prob = pulp.LpProblem("hand", pulp.LpMinimize)
v = {(r.zone, r.dc): pulp.LpVariable(f"f_{r.zone}_{r.dc}", 0) for r in hc.itertuples()}
uu = {z: pulp.LpVariable(f"u_{z}", 0) for z in zones}
prob += pulp.lpSum(hc.set_index(["zone", "dc"]).path_unit_cost[k] * x for k, x in v.items()) + pulp.lpSum(I["penalty"] * uu[z] for z in zones)
for z in zones:
    prob += pulp.lpSum(x for (zz, k), x in v.items() if zz == z) + uu[z] == dem[z]
prob += pulp.lpSum(v.values()) <= cap
prob.solve(pulp.PULP_CBC_CMD(msg=False))
best["pulp_alloc"] = [sum(v[(r.zone, k)].value() for k in dcs if (r.zone, k) in v) for r in best.itertuples()]
hc.to_csv(C.OUT / "hand_check_path_costs.csv", index=False); best.to_csv(C.OUT / "hand_check_solution.csv", index=False)
with open(C.OUT / "hand_check.md", "w") as fh:
    fh.write(f"# Step 8 - small instance validated by hand\n\n{C.DISCLAIMER}\n\n")
    fh.write(f"Instance: month {m}; one plant (HUB, capacity reduced to {cap:,} pouches to make it bind); DCs KHI and MUX (both open, fixed cost ignored); "
             f"zones Sukkur (Z03), Quetta (Z04), Multan (Z10). Demand = model demand for {m}, rounded. Lost-sale penalty {I['penalty']:.4f} PKR/pouch.\n\n")
    fh.write("**Step 1 - unit cost of every feasible path** (PKR/pouch = production + primary + DC handling + secondary):\n\n")
    fh.write("| Zone | DC | Production | Primary | Handling | Secondary | Path cost | Demand |\n|---|---|---|---|---|---|---|---|\n")
    for r in hc.itertuples():
        fh.write(f"| {r.zone} | {r.dc} | {r.production:.4f} | {r.primary:.4f} | {r.handling:.2f} | {r.secondary:.4f} | {r.path_unit_cost:.4f} | {r.demand:,} |\n")
    fh.write("\n**Step 2 - choose the cheapest path per zone.** **Step 3 - capacity** "
             f"({cap:,}) < total demand ({sum(dem.values()):,}); every path cost is below the penalty, so serve zones from cheapest to dearest "
             "path and leave the shortage on the dearest zone.\n\n| Zone | DC | Path cost | Demand | Hand allocation | Unmet | PuLP allocation |\n|---|---|---|---|---|---|---|\n")
    for r in best.itertuples():
        fh.write(f"| {r.zone} | {r.dc} | {r.path_unit_cost:.4f} | {r.demand:,} | {r.hand_alloc:,.0f} | {r.hand_unmet:,.0f} | {r.pulp_alloc:,.0f} |\n")
    fh.write(f"\nHand objective = sum(allocation x path cost) + unmet x penalty = **PKR {hand_cost:,.2f}**; PuLP objective = **PKR {pulp.value(prob.objective):,.2f}**. "
             f"Difference: {abs(hand_cost - pulp.value(prob.objective)):.4f}.\n\nFlow balance: HUB dispatch = {sum(alloc):,.0f} = sum of zone allocations; "
             "each zone allocation + unmet = demand.\n\nNote: the arithmetic above was produced by script; each team member should re-do the path-cost and allocation "
             "lines on paper or in the Excel 'Hand_Check' sheet before submission.\n")
print(open(C.OUT / "hand_check.md").read())
