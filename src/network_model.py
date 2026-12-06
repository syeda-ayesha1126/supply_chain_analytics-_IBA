"""Core network model: as-is baseline rule, transportation LP and location-allocation MILP (PuLP/CBC).

Illustrative model built from public information and synthetic data. Not company internal data.
"""
import math
from dataclasses import dataclass, field
import numpy as np
import pandas as pd
import pulp
import config as C


def load():
    T = {k: pd.read_csv(C.DATA / f"{k}.csv") for k in ["demand_monthly", "supply", "lanes_and_distances", "freight_rates",
                                                       "dc_costs", "inventory_params"]}
    return T


@dataclass
class Params:
    """All scenario/sensitivity levers. Defaults = base case."""
    freight_mult: float = 1.0          # all freight
    primary_rate_mult: float = 1.0     # primary freight only (sensitivity)
    primary_discount: float = 0.0      # volume discount on primary lanes
    demand_mult: float = 1.0
    hub_cap_mult: float = 1.0
    hub_outage_months: tuple = ()      # months with HUB capacity 0
    dc_fixed_mult: float = 1.0
    cpl_fee_mult: float = 1.0          # multiplies co-pack premium over BOM cost
    cpl_retainer_mult: float = 1.0     # multiplies co-packer monthly retainer
    penalty: float = C.LOST_SALE_PENALTY
    closed_dcs: tuple = ()             # DCs forced unavailable
    label: str = "base"


def build_inputs(T, P: Params):
    d = T["demand_monthly"].copy()
    d["D"] = d.unconstrained_demand * P.demand_mult
    months = sorted(d.month.unique())
    D = {(r.zone_id, r.month): r.D for r in d.itertuples()}
    L = T["lanes_and_distances"].set_index("lane_id"); F = T["freight_rates"].set_index("lane_id")
    sup = T["supply"].set_index("plant_id"); dcc = T["dc_costs"].set_index("dc_id")
    plants, dcs, zones = list(sup.index), list(dcc.index), sorted(d.zone_id.unique())

    def lane_cost(lid):
        ech = L.at[lid, "echelon"]; km = L.at[lid, "road_km"]
        perkm = F.at[lid, "pkr_per_unit_km"] * (P.primary_rate_mult if ech == "primary" else 1.0)
        c = (F.at[lid, "pkr_per_unit"] + perkm * km) * P.freight_mult
        if ech == "primary":
            c *= (1 - P.primary_discount)
        return c

    prim = {(p, k): lane_cost(f"P-{p}-{k}") for p in plants for k in dcs}
    sec = {(k, z): lane_cost(f"S-{k}-{z}") for k in dcs for z in zones}
    feas = {(k, z): int(L.at[f"S-{k}-{z}", "feasible"]) for k in dcs for z in zones}
    lead = {(k, z): int(L.at[f"S-{k}-{z}", "lead_time_days"]) for k in dcs for z in zones}
    km = {(k, z): L.at[f"S-{k}-{z}", "road_km"] for k in dcs for z in zones}
    kmp = {(p, k): L.at[f"P-{p}-{k}", "road_km"] for p in plants for k in dcs}
    var = sup.variable_cost_pkr_per_unit.to_dict()
    var["CPL"] = C.BOM_POUCH_MATERIAL_COST + (var["CPL"] - C.BOM_POUCH_MATERIAL_COST) * P.cpl_fee_mult
    cap = {(p, m): sup.at[p, "dispatch_capacity_month"] * (P.hub_cap_mult if p == "HUB" else 1.0) for p in plants for m in months}
    for m in P.hub_outage_months:
        cap[("HUB", m)] = 0.0
    inv = T["inventory_params"].set_index("dc_id")
    hold_m = {k: (inv.at[k, "safety_stock"] + inv.at[k, "lot_adjusted_eoq"] / 2) * C.HOLDING_PKR_PER_UNIT_YEAR / 12 for k in dcs}
    return dict(months=months, D=D, plants=plants, dcs=dcs, zones=zones, prim=prim, sec=sec, feas=feas, lead=lead, km=km, kmp=kmp,
                var=var, cap=cap, minc=sup.min_commitment_month.to_dict(), fee={p: f * (P.cpl_retainer_mult if p == "CPL" else 1) for p, f in sup.contract_fee_pkr_month.to_dict().items()},
                fixed={k: dcc.at[k, "fixed_monthly_pkr"] * P.dc_fixed_mult for k in dcs}, hand=dcc.handling_pkr_per_unit.to_dict(),
                dccap=dcc.throughput_capacity_month.to_dict(), hold_m=hold_m, penalty=P.penalty, inv=inv)


# ------------------------------------------------------------------ exact pooled inventory (post-hoc, linked to M2)
def pooled_inventory_cost(I, flows_sec, open_dcs, n_months):
    """Safety stock by square-root pooling of M2 regional demand variance; cycle stock = EOQ/2 (M2 order cost)."""
    inv = I["inv"]
    zreg = {z: v[3] for z, v in C.ZONES.items()}; zsh = {z: v[4] for z, v in C.ZONES.items()}
    tot = flows_sec.groupby(["origin", "destination"]).qty.sum()
    zone_tot = flows_sec.groupby("destination").qty.sum()
    rows = []
    for k in open_dcs:
        a = {z: (tot.get((k, z), 0) / zone_tot[z]) if zone_tot.get(z, 0) > 0 else 0 for z in I["zones"]}
        if sum(a.values()) == 0:
            rows.append(dict(dc=k, safety_stock=0, cycle_stock=0, holding_pkr=0)); continue
        var_d = 0.0; mu = 0.0
        for r in set(zreg.values()):
            sig_r = inv.at[r, "demand_sd_daily"]; mu_r = inv.at[r, "mean_daily_demand"]
            part = sum(a[z] * zsh[z] for z in I["zones"] if zreg[z] == r)
            var_d += (part * sig_r) ** 2; mu += part * mu_r
        Lk, sLk = inv.at[k, "lead_time_mean_days"], inv.at[k, "lead_time_sd_days"]
        ss = C.Z_SERVICE * math.sqrt(Lk * var_d + (sLk * mu) ** 2)
        annual = mu * 364
        eoq = math.sqrt(2 * annual * C.ORDER_COST / C.HOLDING_PKR_PER_UNIT_YEAR)
        h = (ss + eoq / 2) * C.HOLDING_PKR_PER_UNIT_YEAR * n_months / 12
        rows.append(dict(dc=k, safety_stock=ss, cycle_stock=eoq / 2, holding_pkr=h))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ as-is baseline (explicit rule)
def baseline(T, P: Params = Params()):
    """Rule: every zone is served by its M2 regional DC; all six DCs open; HUB is the only source;
    if monthly demand exceeds HUB capacity, every zone is rationed pro rata."""
    I = build_inputs(T, P); home = {z: v[3] for z, v in C.ZONES.items()}
    for z in I["zones"]:
        if home[z] in P.closed_dcs:   # fallback rule: nearest feasible open DC
            cands = [k for k in I["dcs"] if k not in P.closed_dcs and I["feas"][(k, z)]]
            home[z] = min(cands, key=lambda k: I["km"][(k, z)]) if cands else None  # None = no DC within service window
    fs, fp = [], []
    for m in I["months"]:
        tot = sum(I["D"][(z, m)] for z in I["zones"] if home[z]); frac = min(1.0, I["cap"][("HUB", m)] / tot) if tot else 0
        for z in I["zones"]:
            k = home[z]
            q = I["D"][(z, m)] * frac if k else 0.0
            if k is None:
                k = [d for d in I["dcs"] if d not in P.closed_dcs][0]  # placeholder row carrying unmet demand, zero flow
            fs.append(dict(month=m, origin=k, destination=z, qty=q, unmet=I["D"][(z, m)] - q))
    fs = pd.DataFrame(fs)
    g = fs.groupby(["month", "origin"]).qty.sum().reset_index()
    for r in g.itertuples():
        fp.append(dict(month=r.month, origin="HUB", destination=r.origin, qty=r.qty))
    open_dcs = [k for k in I["dcs"] if k not in P.closed_dcs]
    return evaluate(I, pd.DataFrame(fp), fs, open_dcs, cpl_used=False, model="Baseline (as-is rule)")


def evaluate(I, fp, fs, open_dcs, cpl_used, model):
    n = len(I["months"])
    comp = dict(
        production=sum(r.qty * I["var"][r.origin] for r in fp.itertuples()),
        primary_freight=sum(r.qty * I["prim"][(r.origin, r.destination)] for r in fp.itertuples()),
        handling=sum(r.qty * I["hand"][r.origin] for r in fs.itertuples()),
        secondary_freight=sum(r.qty * I["sec"][(r.origin, r.destination)] for r in fs.itertuples()),
        dc_fixed=sum(I["fixed"][k] for k in open_dcs) * n,
        copack_contract=I["fee"]["CPL"] * n if cpl_used else 0.0,
    )
    invc = pooled_inventory_cost(I, fs, open_dcs, n)
    comp["inventory_holding"] = invc.holding_pkr.sum()
    comp["total_landed_cost"] = sum(comp.values())
    unmet = fs.groupby(["month", "destination"]).unmet.first().sum() if "unmet" in fs else 0
    comp["lost_sales_units"] = unmet
    comp["lost_sales_penalty"] = unmet * I["penalty"]
    comp["total_cost_incl_penalty"] = comp["total_landed_cost"] + comp["lost_sales_penalty"]
    served = fs.qty.sum(); demand = sum(I["D"].values())
    comp["demand_units"] = demand; comp["served_units"] = served; comp["fill_rate"] = served / demand
    comp["cost_per_unit_served"] = comp["total_landed_cost"] / served
    comp["tonne_km"] = (sum(r.qty * I["kmp"][(r.origin, r.destination)] for r in fp.itertuples()) +
                        sum(r.qty * I["km"][(r.origin, r.destination)] for r in fs.itertuples())) * C.TONNES_PER_POUCH
    comp["avg_secondary_lead_days"] = sum(r.qty * I["lead"][(r.origin, r.destination)] for r in fs.itertuples()) / served
    comp["within_service_window_pct"] = sum(r.qty for r in fs.itertuples() if I["feas"][(r.origin, r.destination)]) / served
    comp["open_dcs"] = "+".join(open_dcs); comp["n_open_dcs"] = len(open_dcs); comp["copacker_used"] = int(cpl_used)
    comp["safety_stock_units"] = invc.safety_stock.sum()
    comp["model"] = model
    return dict(summary=comp, primary=fp.assign(model=model), secondary=fs.assign(model=model), inventory=invc.assign(model=model), I=I)


# ------------------------------------------------------------------ optimisation (LP / MILP)
def optimise(T, P: Params = Params(), dc_mode="free", cpl_mode="free", fixed_open=None, model="MILP", msg=False, fair_share=True):
    """dc_mode: 'all' (all available DCs open, LP) | 'free' (binary open decision) | 'fixed' (use fixed_open list)
       cpl_mode: 'off' | 'on' (contracted: min commitment + fee) | 'free' (binary contract decision)"""
    I = build_inputs(T, P)
    M, Pl, K, Z = I["months"], I["plants"], I["dcs"], I["zones"]
    prob = pulp.LpProblem(model.replace(" ", "_"), pulp.LpMinimize)
    x = pulp.LpVariable.dicts("x", [(p, k, m) for p in Pl for k in K for m in M], lowBound=0)
    y = pulp.LpVariable.dicts("y", [(k, z, m) for k in K for z in Z for m in M if I["feas"][(k, z)]], lowBound=0)
    u = pulp.LpVariable.dicts("u", [(z, m) for z in Z for m in M], lowBound=0)
    if dc_mode == "free":
        o = pulp.LpVariable.dicts("open", K, cat="Binary")
    else:
        avail = fixed_open if dc_mode == "fixed" else K
        o = {k: (1 if (k in avail and k not in P.closed_dcs) else 0) for k in K}
    if cpl_mode == "free":
        w = pulp.LpVariable("use_CPL", cat="Binary")
    else:
        w = 1 if cpl_mode == "on" else 0
    n = len(M)
    prob += (pulp.lpSum((I["var"][p] + I["prim"][(p, k)]) * x[(p, k, m)] for p in Pl for k in K for m in M)
             + pulp.lpSum((I["hand"][k] + I["sec"][(k, z)]) * v for (k, z, m), v in y.items())
             + pulp.lpSum((I["fixed"][k] + I["hold_m"][k]) * n * o[k] for k in K)
             + I["fee"]["CPL"] * n * w
             + pulp.lpSum(I["penalty"] * u[(z, m)] for z in Z for m in M))
    for m in M:
        # service-equity rule: no zone may be rationed more than under the as-is pro-rata rule (HUB-only shortage ratio)
        tot = sum(I["D"][(z, m)] for z in Z)
        ratio = max(0.0, 1 - I["cap"][("HUB", m)] / tot) if tot else 0.0
        for z in Z:
            prob += pulp.lpSum(y[(k, z, m)] for k in K if (k, z, m) in y) + u[(z, m)] == I["D"][(z, m)], f"demand_{z}_{m}"
            if fair_share:
                prob += u[(z, m)] <= I["D"][(z, m)] * ratio + 1e-6, f"fair_{z}_{m}"
        for k in K:
            out = pulp.lpSum(y[(k, z, m)] for z in Z if (k, z, m) in y)
            prob += pulp.lpSum(x[(p, k, m)] for p in Pl) == out, f"balance_{k}_{m}"
            prob += out <= I["dccap"][k] * o[k], f"dccap_{k}_{m}"
        prob += pulp.lpSum(x[("HUB", k, m)] for k in K) <= I["cap"][("HUB", m)], f"cap_HUB_{m}"
        prob += pulp.lpSum(x[("CPL", k, m)] for k in K) <= I["cap"][("CPL", m)] * w, f"cap_CPL_{m}"
        prob += pulp.lpSum(x[("CPL", k, m)] for k in K) >= I["minc"]["CPL"] * w, f"min_CPL_{m}"
    for k in P.closed_dcs:
        if dc_mode == "free":
            prob += o[k] == 0
    status = prob.solve(pulp.PULP_CBC_CMD(msg=msg, gapRel=1e-6))
    st = pulp.LpStatus[prob.status]
    if st != "Optimal":
        return dict(status=st, summary=dict(model=model, status=st), I=I)
    val = lambda v: v.value() if hasattr(v, "value") else v
    open_dcs = [k for k in K if round(val(o[k]) or 0) == 1]
    fp = pd.DataFrame([dict(month=m, origin=p, destination=k, qty=x[(p, k, m)].value()) for p in Pl for k in K for m in M if x[(p, k, m)].value() > 1e-6])
    fs = pd.DataFrame([dict(month=m, origin=k, destination=z, qty=v.value()) for (k, z, m), v in y.items() if v.value() > 1e-6],
                      columns=["month", "origin", "destination", "qty"])
    if fp.empty:
        fp = pd.DataFrame(columns=["month", "origin", "destination", "qty"])
    um = {(z, m): u[(z, m)].value() for z in Z for m in M}
    fs["unmet"] = [um[(r.destination, r.month)] for r in fs.itertuples()]
    # zones fully unmet in a month would be missing from fs: add zero-flow rows to keep unmet accounting
    miss = [(z, m) for (z, m), v in um.items() if v > 1e-6 and not ((fs.destination == z) & (fs.month == m)).any()]
    if miss:
        fs = pd.concat([fs, pd.DataFrame([dict(month=m, origin=open_dcs[0], destination=z, qty=0.0, unmet=um[(z, m)]) for z, m in miss])])
    res = evaluate(I, fp, fs, open_dcs, cpl_used=bool(round(val(w))), model=model)
    res["status"] = st; res["objective"] = pulp.value(prob.objective); res["summary"]["status"] = st
    res["summary"]["solver_objective"] = res["objective"]
    return res
