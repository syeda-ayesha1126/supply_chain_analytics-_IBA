"""Step 1 - generate the linked network dataset (seed 42).

Run:  python src/generate_data.py
Reads Milestone 2 files from inputs_from_M2/ and writes normalised CSVs to data/.
Illustrative model built from public information and synthetic data. Not company internal data.
"""
import math
import numpy as np
import pandas as pd
import config as C

rng = np.random.default_rng(C.SEED)
C.DATA.mkdir(exist_ok=True)


def month_index():
    return pd.period_range(C.HORIZON_START, C.HORIZON_END, freq="M")


# ------------------------------------------------------------------ nodes
def build_nodes(storage_cap):
    rows = []
    for pid, (name, lat, lon, status, prov, note) in C.PLANTS.items():
        rows.append(dict(node_id=pid, node_type="plant", name=name, lat=lat, lon=lon, m2_region="",
                         status=status, capacity=C.SUPPLY[pid]["capacity"], capacity_uom="pouches/month",
                         provenance=prov, note=note))
    for d, (name, lat, lon) in C.DCS.items():
        rows.append(dict(node_id=d, node_type="dc", name=name, lat=lat, lon=lon, m2_region=d,
                         status="existing (as-is) / candidate (MILP)", capacity=storage_cap[d] * C.DC_THROUGHPUT_TURNS,
                         capacity_uom="pouches/month throughput", provenance="ASSUMED",
                         note="M2 regional location; exact site not verified (speculative). City-centre coordinates."))
    for z, (name, lat, lon, reg, share, sdays) in C.ZONES.items():
        rows.append(dict(node_id=z, node_type="zone", name=name, lat=lat, lon=lon, m2_region=reg,
                         status="demand zone", capacity=np.nan, capacity_uom="",
                         provenance="ASSUMED", note=f"Share {share:.2f} of M2 {reg} demand (assumed split); max service {sdays} days"))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ demand
def build_demand():
    d = pd.read_csv(C.M2 / "demand_daily.csv", parse_dates=["date"])
    d = d[(d.sku == C.SKU) & (d.location != "HUB")]  # HUB rows in M2 are internal transfers, not consumer demand
    d = d[(d.date >= C.HORIZON_START) & (d.date <= C.HORIZON_END)].copy()
    d["month"] = d.date.dt.to_period("M")
    g = d.groupby(["month", "location"]).agg(gross=("gross_demand", "sum"), fulfilled=("fulfilled_demand", "sum"),
                                             promo_days=("promotion", "sum"), season_days=("seasonality", "sum"),
                                             days=("date", "count")).reset_index()
    # planning year Jul-Jun; seasonal index = month / mean month of that planning year (averages exactly 1.0)
    g["plan_year"] = g.month.apply(lambda p: f"FY{(p.year + 1) if p.month >= 7 else p.year}")
    g["seasonality_index"] = g.gross / g.groupby(["plan_year", "location"]).gross.transform("mean")
    rows = []
    for _, r in g.iterrows():
        for z, (name, lat, lon, reg, share, sdays) in C.ZONES.items():
            if reg != r.location:
                continue
            rows.append(dict(month=str(r.month), plan_year=r.plan_year, sku=C.SKU, zone_id=z, m2_region=reg,
                             zone_share=share,
                             unconstrained_demand=round(r.gross * share, 2), fulfilled_demand=round(r.fulfilled * share, 2),
                             seasonality_index=round(r.seasonality_index, 6),
                             promo_flag=int(r.promo_days / r.days >= 0.25), season_event_flag=int(r.season_days > 0),
                             uom="pouches", provenance="SYNTHETIC (M2 seed 42) x ASSUMED zone share"))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ lanes, freight
def build_lanes():
    nodes = {**{k: (v[1], v[2]) for k, v in C.PLANTS.items()}, **{k: (v[1], v[2]) for k, v in C.DCS.items()},
             **{k: (v[1], v[2]) for k, v in C.ZONES.items()}}
    rows = []
    for p in C.PLANTS:
        for d in C.DCS:
            s = C.haversine_km(*nodes[p], *nodes[d]); km = C.road_km(*nodes[p], *nodes[d])
            rows.append(dict(lane_id=f"P-{p}-{d}", echelon="primary", origin=p, destination=d, mode="road FTL",
                             straight_km=round(s, 1), circuity=C.CIRCUITY, road_km=round(km, 1),
                             lead_time_days=1 + math.ceil(km / C.KM_PER_DAY_PRIMARY), max_service_days=np.nan,
                             feasible=1, service_restriction="none", provenance="DERIVED (haversine x ASSUMED circuity)"))
    for d in C.DCS:
        for z, zz in C.ZONES.items():
            s = C.haversine_km(*nodes[d], *nodes[z]); km = C.road_km(*nodes[d], *nodes[z])
            lead = max(1, math.ceil(km / C.KM_PER_DAY_SECONDARY))
            feas = int(lead <= zz[5])
            rows.append(dict(lane_id=f"S-{d}-{z}", echelon="secondary", origin=d, destination=z, mode="road LTL/milk-run",
                             straight_km=round(s, 1), circuity=C.CIRCUITY, road_km=round(km, 1), lead_time_days=lead,
                             max_service_days=zz[5], feasible=feas,
                             service_restriction="" if feas else f"lead {lead}d exceeds {zz[5]}d service window",
                             provenance="DERIVED (haversine x ASSUMED circuity)"))
    return pd.DataFrame(rows)


def build_freight(lanes):
    rows = []
    for _, l in lanes.iterrows():
        f = C.FREIGHT[l.echelon]
        rows.append(dict(lane_id=l.lane_id, currency="PKR", pkr_per_unit=f["fixed_pkr_per_unit"],
                         pkr_per_unit_km=C.per_pouch_km(l.echelon), unit="pouch",
                         truck_rate_pkr_per_km=f["truck_rate_pkr_km"], truck_capacity_cartons=f["truck_cap_cartons"],
                         fuel_index_base=1.0, fuel_share=C.FUEL_SHARE_OF_FREIGHT, min_charge_pkr=f["min_charge_pkr"],
                         discount_rate=0.0,
                         discount_rule=(f"scenario only: {C.VOLUME_DISCOUNT['rate']:.0%} if annual primary volume >= "
                                        f"{C.VOLUME_DISCOUNT['threshold_pouches_year']:,} pouches") if l.echelon == "primary" else "",
                         provenance="ASSUMED (no public tariff used)"))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ supply, DC, inventory, constraints, scenarios
def build_supply():
    return pd.DataFrame([dict(plant_id=p, sku=C.SKU, dispatch_capacity_month=s["capacity"], uom="pouches",
                              variable_cost_pkr_per_unit=round(s["var_cost"], 6), min_commitment_month=s["min_commit"],
                              contract_fee_pkr_month=s["contract_fee"], status=C.PLANTS[p][3],
                              capacity_provenance=s["cap_prov"], cost_provenance=s["cost_prov"]) for p, s in C.SUPPLY.items()])


def build_dc_costs(storage_cap):
    return pd.DataFrame([dict(dc_id=d, fixed_monthly_pkr=c["fixed"], handling_pkr_per_unit=c["handling"],
                              storage_capacity_pouches=storage_cap[d], throughput_capacity_month=storage_cap[d] * C.DC_THROUGHPUT_TURNS,
                              opening_decision_asis=1, holding_pkr_per_unit_year=round(C.HOLDING_PKR_PER_UNIT_YEAR, 6),
                              provenance="fixed/handling ASSUMED (allocated avoidable 3PL cost); storage DERIVED from M2; holding DERIVED from M2")
                         for d, c in C.DC_COSTS.items()])


def build_inventory_params():
    m = pd.read_csv(C.M2 / "inventory_metrics.csv")
    m = m[(m.SKU == C.SKU) & (m.Location.isin(C.DCS))]
    return pd.DataFrame(dict(dc_id=m.Location, sku=m.SKU, cycle_service_level=0.95, z=m.Z,
                             mean_daily_demand=m["Mean demand"], demand_sd_daily=m["Demand SD"],
                             lead_time_mean_days=m["Mean lead days"], lead_time_sd_days=m["Lead SD"],
                             safety_stock=m["Safety stock"], reorder_point=m["Calculated ROP"],
                             lot_adjusted_eoq=m["Lot adjusted EOQ"], annual_holding_rate=C.HOLDING_RATE,
                             unit_value_pkr=m["Unit PKR"], provenance="DERIVED from M2 inventory_metrics.csv (not re-invented)"))


def build_constraints():
    rows = [("C01", "service time", "all secondary lanes", "lead_time_days <= zone max_service_days (2 days; Quetta 3)", "days", "hard", "ASSUMED"),
            ("C02", "plant capacity", "HUB", C.SUPPLY["HUB"]["capacity"], "pouches/month", "hard", C.SUPPLY["HUB"]["cap_prov"]),
            ("C03", "plant capacity", "CPL", C.SUPPLY["CPL"]["capacity"], "pouches/month", "hard", "ASSUMED"),
            ("C04", "contract minimum", "CPL (only if contracted)", C.SUPPLY["CPL"]["min_commit"], "pouches/month", "hard", "ASSUMED"),
            ("C05", "DC capacity", "each DC", "M2 storage capacity x 4 turns/month", "pouches/month", "hard", "ASSUMED"),
            ("C06", "fleet capacity", "primary truck", C.FREIGHT["primary"]["truck_cap_cartons"], "cartons/truck", "cost basis", "ASSUMED"),
            ("C07", "fleet capacity", "secondary truck", C.FREIGHT["secondary"]["truck_cap_cartons"], "cartons/truck", "cost basis", "ASSUMED"),
            ("C08", "sourcing restriction", "zones", "zones are served only from DCs (no plant-direct delivery)", "", "hard", "ASSUMED"),
            ("C09", "sourcing restriction", "single sourcing", "not enforced; split zone allocation allowed (LP relaxation)", "", "modelling choice", "ASSUMED"),
            ("C10", "demand", "zones", "served + unmet = unconstrained demand; unmet penalised", "pouches", "hard", "DERIVED")]
    return pd.DataFrame(rows, columns=["constraint_id", "type", "applies_to", "value", "uom", "hardness", "provenance"])


def build_scenarios():
    rows = [("S0", "Base", "none", 0, "Base assumptions"),
            ("S1", "Fuel +15%", "freight", 0.15, f"Freight x (1 + {C.FUEL_SHARE_OF_FREIGHT} x 0.15) = +6.75%"),
            ("S2", "Demand +20%", "unconstrained demand", 0.20, "All zones and months x 1.20"),
            ("S3", "Plant outage", "HUB capacity", -1.0, "HUB unavailable for the peak month 2025-08 (capacity 0)"),
            ("S4", "One DC unavailable", "DC availability", "FSD", "Central Punjab DC (FSD, retained in the optimised design) unavailable all horizon; KHI closure tested separately"),
            ("S5", "Volume freight discount", "primary freight", -C.VOLUME_DISCOUNT["rate"],
             f"{C.VOLUME_DISCOUNT['rate']:.0%} off primary lanes when annual primary volume >= {C.VOLUME_DISCOUNT['threshold_pouches_year']:,}")]
    return pd.DataFrame(rows, columns=["scenario_id", "name", "parameter", "change", "description"]).assign(provenance="ASSUMED")


# ------------------------------------------------------------------ shipments
def build_shipments(demand, lanes, freight):
    months = month_index()
    fuel = pd.Series(1.0 + np.cumsum(rng.normal(0, 0.015, len(months))), index=[str(m) for m in months]).clip(0.9, 1.15)
    L = lanes.set_index("lane_id"); F = freight.set_index("lane_id")
    home_dc = {z: v[3] for z, v in C.ZONES.items()}  # as-is dispatch rule: zone served by its M2 regional DC
    total_q = demand.fulfilled_demand.sum()
    rows = []
    sid = 0
    for _, r in demand.iterrows():
        z = r.zone_id; d = home_dc[z]; lane = f"S-{d}-{z}"
        ship_boxes = int(round(r.fulfilled_demand / C.POUCHES_PER_BOX))
        short_boxes = max(0, int(round((r.unconstrained_demand - r.fulfilled_demand) / C.POUCHES_PER_BOX)))
        n = max(1, int(round(C.TARGET_SECONDARY_LINES * r.fulfilled_demand / total_q * rng.uniform(0.9, 1.1))))
        n = min(n, ship_boxes) if ship_boxes > 0 else 1
        w = rng.dirichlet(np.ones(n) * 2.0)
        boxes = np.ones(n, dtype=int) + rng.multinomial(max(0, ship_boxes - n), w) if ship_boxes >= n else np.zeros(n, dtype=int)
        short = np.zeros(n, dtype=int)
        if short_boxes > 0:
            k = max(1, int(0.4 * n)); idx = rng.choice(n, k, replace=False)
            short[idx] = rng.multinomial(short_boxes, np.ones(k) / k)
        per = pd.Period(r.month)
        km = L.at[lane, "road_km"]; lead = int(L.at[lane, "lead_time_days"]); sdays = C.ZONES[z][5]
        ndist = C.DISTRIBUTORS_PER_ZONE[z]
        for i in range(n):
            sid += 1
            od = per.start_time + pd.Timedelta(days=int(rng.integers(0, per.days_in_month)))
            disp = od + pd.Timedelta(days=int(rng.random() < 0.3))
            promised = od + pd.Timedelta(days=sdays + 1)
            p_late = C.LATE_PROB_BASE + 0.06 * (lead - 1)
            delay = 0 if rng.random() > p_late else (1 if rng.random() < 0.75 else 2)
            deliv = disp + pd.Timedelta(days=lead + delay)
            q = int(boxes[i]) * C.POUCHES_PER_BOX; oq = q + int(short[i]) * C.POUCHES_PER_BOX
            fi = fuel[r.month]
            var = q * (F.at[lane, "pkr_per_unit"] + F.at[lane, "pkr_per_unit_km"] * km)
            fr = max(F.at[lane, "min_charge_pkr"], var) * (1 + C.FUEL_SHARE_OF_FREIGHT * (fi - 1)) if q > 0 else 0.0
            is_open = deliv > pd.Timestamp(C.HORIZON_END)
            rows.append(dict(shipment_id=f"SH{sid:06d}", order_id=f"SO{sid:06d}", echelon="secondary", lane_id=lane,
                             origin=d, destination=z, distributor_id=f"{z}-D{int(rng.integers(1, ndist + 1)):02d}",
                             order_date=od.date(), dispatch_date=disp.date(), promised_date=promised.date(),
                             delivered_date=None if is_open else deliv.date(),
                             ordered_qty_pouches=oq, shipped_qty_pouches=q, road_km=km, fuel_index=round(fi, 4),
                             freight_pkr=round(fr, 2), damaged_pouches=int(rng.binomial(q, C.DAMAGE_RATE)) if q else 0,
                             status="in transit (open)" if is_open else "delivered"))
    # primary shipments re-use M2 replenishment orders (HUB -> regional DC) inside the horizon
    ro = pd.read_csv(C.M2 / "replenishment_orders.csv", parse_dates=["order_date", "approval_date", "expected_date", "actual_receipt_date"])
    ro = ro[(ro.sku == C.SKU) & (ro.order_date >= C.HORIZON_START) & (ro.order_date <= C.HORIZON_END)]
    for _, o in ro.iterrows():
        lane = f"P-HUB-{o.location}"; km = L.at[lane, "road_km"]; m = str(o.order_date.to_period("M")); fi = fuel[m]
        q = 0 if pd.isna(o.received_quantity) else int(o.received_quantity)
        var = q * (F.at[lane, "pkr_per_unit"] + F.at[lane, "pkr_per_unit_km"] * km) * (1 + C.FUEL_SHARE_OF_FREIGHT * (fi - 1))
        rows.append(dict(shipment_id=f"PR-{o.order_id}", order_id=o.order_id, echelon="primary", lane_id=lane, origin="HUB",
                         destination=o.location, distributor_id="", order_date=o.order_date.date(), dispatch_date=o.approval_date.date(),
                         promised_date=o.expected_date.date(),
                         delivered_date=None if pd.isna(o.actual_receipt_date) else o.actual_receipt_date.date(),
                         ordered_qty_pouches=int(o.ordered_quantity), shipped_qty_pouches=q, road_km=km, fuel_index=round(fi, 4),
                         freight_pkr=round(var, 2), damaged_pouches=int(rng.binomial(q, C.DAMAGE_RATE / 2)) if q else 0,
                         status="open (M2 order not received)" if pd.isna(o.actual_receipt_date) else "delivered"))
    s = pd.DataFrame(rows)
    s["cartons_equiv"] = (s.shipped_qty_pouches / C.POUCHES_PER_CARTON).round(4)
    s["tonnes"] = (s.shipped_qty_pouches * C.TONNES_PER_POUCH).round(6)
    dd = pd.to_datetime(s.delivered_date); pd_ = pd.to_datetime(s.promised_date)
    s["on_time"] = np.where(dd.isna(), np.nan, (dd <= pd_).astype(float))
    s["in_full"] = (s.shipped_qty_pouches >= s.ordered_qty_pouches).astype(int)
    s["otif"] = np.where(dd.isna(), np.nan, ((dd <= pd_) & (s.in_full == 1)).astype(float))
    s["sku"] = C.SKU; s["provenance"] = np.where(s.echelon == "primary", "SYNTHETIC (M2 replenishment orders, seed 42)", "SYNTHETIC (seed 42)")
    return s


def main():
    cp = pd.read_csv(C.M2 / "costs_and_policy.csv")
    storage_cap = cp[(cp.sku == C.SKU) & (cp.location.isin(C.DCS))].set_index("location").capacity.to_dict()
    nodes = build_nodes(storage_cap); demand = build_demand(); lanes = build_lanes(); freight = build_freight(lanes)
    tables = dict(nodes=nodes, demand_monthly=demand, supply=build_supply(), lanes_and_distances=lanes,
                  freight_rates=freight, dc_costs=build_dc_costs(storage_cap), inventory_params=build_inventory_params(),
                  constraints=build_constraints(), scenarios=build_scenarios())
    tables["shipments"] = build_shipments(demand, lanes, freight)
    for k, v in tables.items():
        v.to_csv(C.DATA / f"{k}.csv", index=False)
        print(f"{k:22s} {len(v):>7,} rows")


if __name__ == "__main__":
    main()
