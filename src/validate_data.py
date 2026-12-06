"""Step 2 - validate the generated dataset. Writes outputs/validation_report.csv and .md.
Run: python src/validate_data.py
"""
import numpy as np
import pandas as pd
import config as C

C.OUT.mkdir(exist_ok=True)
T = {n: pd.read_csv(C.DATA / f"{n}.csv") for n in ["nodes", "demand_monthly", "supply", "lanes_and_distances", "freight_rates",
                                                    "dc_costs", "shipments", "inventory_params", "constraints", "scenarios"]}
res = []


def check(name, ok, detail):
    res.append(dict(check=name, result="PASS" if ok else "FAIL", detail=detail))


n, d, s, l, f = T["nodes"], T["demand_monthly"], T["shipments"], T["lanes_and_distances"], T["freight_rates"]
ids = set(n.node_id)
check("Primary keys unique", n.node_id.is_unique and s.shipment_id.is_unique and l.lane_id.is_unique and f.lane_id.is_unique,
      "node_id, shipment_id, lane_id unique")
check("FK lanes -> nodes", set(l.origin).issubset(ids) and set(l.destination).issubset(ids), "all lane origins/destinations exist in nodes")
check("FK freight -> lanes", set(f.lane_id) == set(l.lane_id), "one freight row per lane")
check("FK shipments -> lanes", set(s.lane_id).issubset(set(l.lane_id)), f"{s.lane_id.nunique()} lanes used")
check("FK demand -> zones", set(d.zone_id).issubset(set(n[n.node_type == 'zone'].node_id)), "")
check("FK dc_costs/inventory -> DCs", set(T["dc_costs"].dc_id) == set(T["inventory_params"].dc_id) == set(n[n.node_type == 'dc'].node_id), "")
used_infeasible = s.merge(l[["lane_id", "feasible"]], on="lane_id").query("feasible == 0")
check("No shipment on service-infeasible lane", len(used_infeasible) == 0, f"{len(used_infeasible)} rows")
for a, b in [("order_date", "dispatch_date"), ("order_date", "promised_date")]:
    bad = (pd.to_datetime(s[a]) > pd.to_datetime(s[b])).sum(); check(f"Date order {a} <= {b}", bad == 0, f"{bad} violations")
dd = pd.to_datetime(s.delivered_date)
bad = (dd < pd.to_datetime(s.dispatch_date)).sum(); check("Date order dispatch <= delivered", bad == 0, f"{bad} violations")
check("Quantities non-negative", (s[["ordered_qty_pouches", "shipped_qty_pouches", "damaged_pouches"]] >= 0).all().all(), "")
check("Shipped <= ordered", (s.shipped_qty_pouches <= s.ordered_qty_pouches).all(), "")
check("Damage <= shipped", (s.damaged_pouches <= s.shipped_qty_pouches).all(), "")
sec = s[s.echelon == "secondary"]
check("Secondary quantities in whole display boxes (24)", (sec.shipped_qty_pouches % C.POUCHES_PER_BOX == 0).all(), "UOM from BOM v1.0")
check("Freight non-negative, positive when shipped", (s.freight_pkr >= 0).all() and (s.loc[s.shipped_qty_pouches > 0, "freight_pkr"] > 0).all(), "")
check("Units: tonnes = pouches x carton kg / 288 / 1000", np.allclose(s.tonnes, s.shipped_qty_pouches * C.TONNES_PER_POUCH, atol=1e-5), "")
miss = s.drop(columns=["delivered_date", "on_time", "otif", "distributor_id"]).isna().sum().sum()
openc = dd.isna().sum()
check("Missingness only in deliberate open cases", miss == 0, f"{openc} open shipments with blank delivered_date (kept deliberately)")
check("Shipment volume >= 15,000 rows", len(s) >= 15000, f"{len(s):,} rows ({len(sec):,} secondary, {len(s) - len(sec):,} primary)")
months = d.month.nunique(); check("Demand >= 24 months x all zones", months >= 24 and len(d) == months * 12, f"{months} months x 12 zones")
si = d.groupby(["plan_year", "zone_id"]).seasonality_index.mean()
check("Seasonal index averages 1.0 per planning year", np.allclose(si, 1.0), f"max deviation {abs(si - 1).max():.2e}")
sh = pd.Series({z: v[4] for z, v in C.ZONES.items()}).groupby(pd.Series({z: v[3] for z, v in C.ZONES.items()})).sum()
check("Zone shares sum to 1 per M2 region", np.allclose(sh, 1.0), "")
m2 = pd.read_csv(C.M2 / "demand_daily.csv", parse_dates=["date"])
m2 = m2[(m2.location != "HUB") & (m2.date >= C.HORIZON_START) & (m2.date <= C.HORIZON_END)]
check("Demand reconciles to M2 regional totals", np.isclose(d.unconstrained_demand.sum(), m2.gross_demand.sum(), rtol=1e-6)
      and np.isclose(d.fulfilled_demand.sum(), m2.fulfilled_demand.sum(), rtol=1e-6),
      f"gross {d.unconstrained_demand.sum():,.0f} vs M2 {m2.gross_demand.sum():,.0f}; fulfilled {d.fulfilled_demand.sum():,.0f} vs M2 {m2.fulfilled_demand.sum():,.0f}")
sec2 = sec.assign(month=pd.to_datetime(sec.order_date).dt.to_period("M").astype(str))
g = sec2.groupby(["month", "destination"]).shipped_qty_pouches.sum()
dm = d.set_index(["month", "zone_id"]).fulfilled_demand
gap = (g.reindex(dm.index).fillna(0) - dm).abs()
check("Secondary shipments reconcile to fulfilled demand (zone-month, box rounding)", gap.max() <= C.POUCHES_PER_BOX / 2 + 1e-6,
      f"max abs gap {gap.max():.1f} pouches; total gap {(g.sum() - dm.sum()):,.0f}")
g2 = sec2.groupby(["month", "destination"]).ordered_qty_pouches.sum()
du = d.set_index(["month", "zone_id"]).unconstrained_demand
gap2 = (g2.reindex(du.index).fillna(0) - du).abs()
check("Ordered quantity reconciles to unconstrained demand (box rounding)", gap2.max() <= C.POUCHES_PER_BOX + 1e-6, f"max abs gap {gap2.max():.1f}")
# one-to-many join must not inflate volume
j = s.merge(l, on="lane_id", how="left").merge(f, on="lane_id", how="left")
check("Join shipments x lanes x freight does not inflate rows/volume", len(j) == len(s) and j.shipped_qty_pouches.sum() == s.shipped_qty_pouches.sum(),
      f"{len(j):,} rows after join")
jd = d.merge(n[n.node_type == "zone"][["node_id", "m2_region"]].rename(columns={"node_id": "zone_id", "m2_region": "r"}), on="zone_id")
check("Join demand x zones does not duplicate demand", np.isclose(jd.unconstrained_demand.sum(), d.unconstrained_demand.sum()), "")
prim = s[s.echelon == "primary"]
check("Primary inflow vs secondary outflow (24 m)", abs(prim.shipped_qty_pouches.sum() - sec.shipped_qty_pouches.sum()) / sec.shipped_qty_pouches.sum() < 0.02,
      f"primary {prim.shipped_qty_pouches.sum():,} vs secondary {sec.shipped_qty_pouches.sum():,} (difference = DC stock change + box rounding)")
inv = T["inventory_params"]; m2i = pd.read_csv(C.M2 / "inventory_metrics.csv")
check("Inventory parameters identical to M2", np.allclose(inv.set_index("dc_id").safety_stock.sort_index(),
      m2i[(m2i.SKU == C.SKU) & m2i.Location.isin(C.DCS)].set_index("Location")["Safety stock"].sort_index()), "safety stock carried forward")

r = pd.DataFrame(res); r.to_csv(C.OUT / "validation_report.csv", index=False)
with open(C.OUT / "validation_report.md", "w") as fh:
    fh.write(f"# Validation report (executed)\n\n{C.DISCLAIMER}\n\n{(r.result == 'PASS').sum()} of {len(r)} checks passed.\n\n")
    fh.write("| Check | Result | Detail |\n|---|---|---|\n")
    for _, x in r.iterrows():
        fh.write(f"| {x.check} | {x.result} | {x.detail} |\n")
print(r.to_string(index=False))
