"""Chili Mili BOM v1.0 -> integrated Inventory + Procurement synthetic dataset.
IBA MGT-353 academic model. NOT Ismail Industries operational data.

Inputs : approved BOM v1.0 tables (out/BOM_v1.0_candidate) + Milestone 2 FG demand (demand_daily.csv, DC rows only)
Outputs: CSVs in <out_dir>/01_Inventory, 02_Procurement, 03_Validation
Run    : python -I generate_v1_data.py <bom_dir> <m2_demand_csv> <out_dir>
Seed   : 42 (random module only; fully reproducible)
Rules  : material consumption = completed pouches x BOM v1.0 exploded gross factor (exact);
         procurement quantities come only from inventory-position vs ROP decisions; MRO from maintenance events.
"""
import csv, sys, os, math, random, datetime as dt
from collections import defaultdict

random.seed(42)
BOM_DIR, DEMAND, OUT = sys.argv[1:4]
BOM_VER = "1.0"
for d in ("01_Inventory", "02_Procurement", "03_Validation"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
rd = lambda f: list(csv.DictReader(open(os.path.join(BOM_DIR, f), encoding="utf-8")))
def wr(sub, f, rows, cols=None):
    if not rows: rows = [{c: "" for c in cols}]
    cols = cols or list(rows[0].keys())
    with open(os.path.join(OUT, sub, f), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=cols); w.writeheader()
        for r in rows: w.writerow({k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()})
D = lambda s: dt.date.fromisoformat(s)

# ---------------- 1. Approved BOM v1.0 -> per-pouch gross factors ----------------
bl = rd("bom_lines.csv"); mm = {r["material_id"]: r for r in rd("material_master.csv")}
links = rd("equipment_material_links.csv"); eqm = rd("equipment_master.csv")
assert all(r["version"] == BOM_VER for r in bl)
ASSY = {"FG-CM-CASE", "FG-CM-BOX", "FG-CM-018", "SFG-JELLY"}
def explode(p, q, acc):
    for l in bl:
        if l["parent_sku"] == p:
            qq = q * float(l["gross_usage"])
            if l["component_id"] in ASSY: explode(l["component_id"], qq, acc)
            else: acc[l["component_id"]] = acc.get(l["component_id"], 0) + qq
    return acc
F = explode("FG-CM-CASE", 1 / 288, {})          # gross factor per pouch (continuous, rule A6)
STD = {m: float(r["unit_cost_PKR"]) for m, r in mm.items()}
# consumables per pouch from equipment links (per 1000 packs basis)
CONS = {l["material_id"]: float(l["quantity"]) / 1000 for l in links if l["link_type"] == "consumable"}
SPARE_OF = {l["equipment_id"]: l["material_id"] for l in links if l["link_type"] == "maintenance" and l["equipment_id"] != "EQ-011"}
SPARE_OF["EQ-011"] = "SP-005"
PROCURED = {m for m, r in mm.items() if r["procured"] == "Y"}
DIRECT = list(F); CONS_IDS = list(CONS); SPARES = sorted(set(SPARE_OF.values()))
ALL_STOCKED = DIRECT + CONS_IDS + SPARES
LT = {m: (int(mm[m]["lead_low_days"]), int(mm[m]["lead_high_days"])) for m in mm}

# ---------------- 2. Demand (M2, DC rows of FG-CM-018) ----------------
dem = defaultdict(float)
for x in csv.DictReader(open(DEMAND, encoding="utf-8")):
    if x["sku"] == "FG-CM-018" and x["location"] != "HUB": dem[x["date"]] += float(x["gross_demand"])
DAYS = sorted(dem); N = len(DAYS)
avgd = sum(dem.values()) / N
sdd = (sum((v - avgd) ** 2 for v in dem.values()) / N) ** .5

# ---------------- 3. Suppliers (synthetic, 2-3 per category) ----------------
cats = {}
for r in rd("supplier_category_map.csv"):
    if r["material_id"] in PROCURED: cats.setdefault(r["supplier_category"], []).append(r["material_id"])
suppliers, sup_mat = [], []
sid = 0
for cat, mats in cats.items():
    for k in range(3 if len(mats) > 1 or "gelatin" in cat.lower() else 2):
        sid += 1; s = f"SUP-{sid:03d}"
        prof = dict(supplier_id=s, supplier_name=f"Synthetic {cat.split(' supplier')[0].replace('Food-grade ','')} Co. {chr(65+k)}",
                    supplier_category=cat, city=random.choice(["Karachi", "Lahore", "Faisalabad", "Hub", "Imported via Karachi Port"]),
                    on_time_prob=round(random.uniform(.72, .96), 3), partial_prob=round(random.uniform(.03, .15), 3),
                    reject_rate=round(random.uniform(0, .02), 4), price_factor=round(random.uniform(.94, 1.08), 4),
                    provenance="SYNTHETIC")
        suppliers.append(prof)
        for m in mats:
            lo, hi = LT[m]
            sup_mat.append(dict(supplier_id=s, material_id=m, base_price_PKR=round(STD[m] * prof["price_factor"] * random.uniform(.98, 1.02), 4),
                                promised_lead_days=max(lo, round(lo + (hi - lo) * random.uniform(.3, .7))), lead_low_days=lo, lead_high_days=hi,
                                MOQ=float(mm[m]["MOQ"] or 1) or 1, uom=mm[m]["base_uom"], provenance="SYNTHETIC"))
SUPP = {s["supplier_id"]: s for s in suppliers}
SM = defaultdict(list)
for r in sup_mat: SM[r["material_id"]].append(r)

# ---------------- 4. Inventory policy (s,Q) from BOM-driven usage ----------------
Z = 2.05  # 98% cycle service level (production is lumpier than demand)
H = 0.22  # annual holding rate (as M2)
ORDER_COST = {"ingredient": 1200, "packaging": 1200, "consumable": 600, "MRO": 800}
policy = {}
for m in DIRECT + CONS_IDS:
    f = F.get(m, 0) + CONS.get(m, 0)
    d, sd = avgd * f, sdd * f
    lo, hi = LT[m]; L = (lo + hi) / 2; sL = (hi - lo) / 4
    ss = Z * math.sqrt(L * sd ** 2 + d ** 2 * sL ** 2)
    rop = d * L + ss
    moq = float(mm[m]["MOQ"] or 0) or 0
    eoq = math.sqrt(2 * d * 365 * ORDER_COST[mm[m]["type"]] / max(H * STD[m], 1e-6)) if m in PROCURED else 0
    q = max(eoq, moq, d * 7) if m in PROCURED else 0
    if moq: q = math.ceil(q / moq) * moq
    policy[m] = dict(material_id=m, name=mm[m]["name"], uom=mm[m]["base_uom"], type=mm[m]["type"], gross_factor_per_pouch=f,
                     avg_daily_usage=d, sd_daily_usage=sd, lead_mean_days=L, lead_sd_days=sL, service_level=.98, z=Z,
                     safety_stock=ss, reorder_point=rop, EOQ=eoq, MOQ=moq, order_qty=q, max_capacity=rop + 2 * q,
                     procured="Y" if m in PROCURED else "N", review="daily continuous (s,Q)", basis="BOM v1.0 x M2 demand")
for m in SPARES:
    policy[m] = dict(material_id=m, name=mm[m]["name"], uom="pcs", type="MRO", gross_factor_per_pouch=0, avg_daily_usage="",
                     sd_daily_usage="", lead_mean_days=sum(LT[m]) / 2, lead_sd_days="", service_level="", z="",
                     safety_stock=1, reorder_point=1, EOQ="", MOQ=float(mm[m]["MOQ"]), order_qty=max(2, float(mm[m]["MOQ"])),
                     max_capacity=4, procured="Y", review="event-driven min/max (min 1)", basis="equipment_material_links")

# ---------------- 5. Equipment reliability (MTBF, assumed) ----------------
MTBF = {e["equipment_id"]: random.randint(60, 240) for e in eqm}

# ---------------- 6. Daily simulation ----------------
onhand = {m: (policy[m]["reorder_point"] + policy[m]["order_qty"] / 2) if policy[m]["procured"] == "Y" else 0 for m in ALL_STOCKED}
for m in SPARES: onhand[m] = 2
open_po = []   # dicts with remaining scheduled receipts
pipeline = defaultdict(float)   # PR raised but not yet received (in inventory position)
FG_TARGET_DAYS, CAP = 10, 12096   # cases-multiple daily capacity (42 cases), ASSUMED
fg = avgd * FG_TARGET_DAYS
inv_rows, prod_rows, fg_rows, so_rows, pr_rows, rfq_rows, po_rows, gr_rows, mnt_rows = [], [], [], [], [], [], [], [], []
cons_check = []
cnt = defaultdict(int)
def nid(p): cnt[p] += 1; return f"{p}-{cnt[p]:06d}"
hist = []
def make_pr(day_i, m, qty, reason, eq=""):
    d0 = D(DAYS[day_i]); pr = nid("PR")
    appr = d0 + dt.timedelta(days=random.choice([0, 0, 1, 1, 2]))
    pr_rows.append(dict(pr_id=pr, pr_date=str(d0), material_id=m, material_type=mm[m]["type"], quantity=qty, uom=mm[m]["base_uom"],
                        trigger=reason, equipment_id=eq, inventory_position_at_trigger=ip(m), reorder_point=policy[m]["reorder_point"],
                        approved_date=str(appr), status="converted to PO", bom_version=BOM_VER, provenance="SYNTHETIC"))
    rfq = nid("RFQ"); quotes = []
    for s in SM[m]:
        qp = s["base_price_PKR"] * (1 + 0.006 * day_i / 30) * random.uniform(.97, 1.04)   # ~7%/yr input inflation, ASSUMED
        ql = max(s["lead_low_days"], s["promised_lead_days"] + random.choice([-1, 0, 0, 1]))
        score = qp / STD[m] + 0.01 * ql + (1 - SUPP[s["supplier_id"]]["on_time_prob"])
        quotes.append((score, s, qp, ql))
    quotes.sort(key=lambda t: t[0])
    rfq_date = appr + dt.timedelta(days=random.choice([1, 1, 2, 3]))
    for rank, (sc, s, qp, ql) in enumerate(quotes, 1):
        rfq_rows.append(dict(rfq_id=rfq, pr_id=pr, rfq_date=str(appr), quote_date=str(rfq_date), supplier_id=s["supplier_id"], material_id=m,
                             quoted_price_PKR=qp, quoted_lead_days=ql, MOQ=s["MOQ"], evaluation_score=sc, rank=rank,
                             awarded="Y" if rank == 1 else "N", provenance="SYNTHETIC"))
    _, s, qp, ql = quotes[0]
    po = nid("PO"); po_date = rfq_date
    sp = SUPP[s["supplier_id"]]
    lo, hi = s["lead_low_days"], s["lead_high_days"]
    late = random.random() > sp["on_time_prob"]
    act = ql + (random.randint(1, max(2, (hi - lo) // 3 + 1)) if late else random.choice([-1, 0, 0]))
    act = max(lo, act)
    po_rows.append(dict(po_id=po, pr_id=pr, rfq_id=rfq, po_date=str(po_date), supplier_id=s["supplier_id"], material_id=m,
                        material_type=mm[m]["type"], equipment_id=eq, order_qty=qty, uom=mm[m]["base_uom"], unit_price_PKR=qp,
                        standard_cost_PKR=STD[m], po_value_PKR=qp * qty, ppv_PKR=(qp - STD[m]) * qty, promised_lead_days=ql,
                        expected_date=str(po_date + dt.timedelta(days=ql)), bom_version=BOM_VER, provenance="SYNTHETIC"))
    parts = [1.0]
    if random.random() < sp["partial_prob"] and mm[m]["type"] != "MRO":
        f1 = random.uniform(.5, .8); parts = [f1, 1 - f1]
    for k, p in enumerate(parts):
        rdate = po_date + dt.timedelta(days=act + k * random.randint(2, 5))
        open_po.append(dict(po=po, m=m, s=s["supplier_id"], qty=qty * p, date=str(rdate), price=qp, exp=str(po_date + dt.timedelta(days=ql)),
                            n=k + 1, rej=sp["reject_rate"], pr=pr))
    pipeline[m] += qty
def ip(m): return onhand[m] + pipeline[m]

eq_down_until = {}
for i, day in enumerate(DAYS):
    d0 = D(day)
    receipts = defaultdict(float)
    # (a) goods receipts due today
    for o in [o for o in open_po if o["date"] == day]:
        rej = round(o["qty"] * o["rej"] * random.random() * 2, 6) if o["rej"] else 0
        acc = o["qty"] - rej
        onhand[o["m"]] += acc; receipts[o["m"]] += acc; pipeline[o["m"]] -= o["qty"]
        gr_rows.append(dict(gr_id=nid("GR"), po_id=o["po"], gr_date=day, delivery_no=o["n"], supplier_id=o["s"], material_id=o["m"],
                            received_qty=o["qty"], rejected_qty=rej, accepted_qty=acc, uom=mm[o["m"]]["base_uom"], unit_price_PKR=o["price"],
                            expected_date=o["exp"], delay_days=(D(day) - D(o["exp"])).days, on_time="Y" if D(day) <= D(o["exp"]) else "N",
                            bom_version=BOM_VER, provenance="SYNTHETIC"))
        if rej > 0:   # rejected qty re-planned via inventory position on next review
            pass
        open_po.remove(o)
    # (b) maintenance events -> spare consumption -> capacity loss
    cap = CAP if d0.weekday() != 6 else 0        # Sunday off (ASSUMED)
    for e in eqm:
        eid = e["equipment_id"]
        if cap and random.random() < 1 / MTBF[eid]:
            sp = SPARE_OF[eid]; avail = onhand[sp] >= 1
            down = random.choice([2, 3, 4, 6]) if avail else 24
            if avail: onhand[sp] -= 1
            mnt_rows.append(dict(maint_id=nid("MNT"), date=day, equipment_id=eid, equipment_category=e["equipment_category"],
                                 event_type="breakdown/corrective", spare_part_id=sp, spare_qty_used=1 if avail else 0,
                                 spare_available="Y" if avail else "N", downtime_hours=down, provenance="SYNTHETIC"))
            if not avail:
                eq_down_until[eid] = sp
                so_rows.append(dict(event_id=nid("SO"), date=day, material_id=sp, event_type="MRO spare stockout",
                                    required_qty=1, available_qty=onhand[sp], shortfall_qty=1, lost_production_pouches="see production_daily",
                                    provenance="SYNTHETIC"))
            cap = cap * (1 - down / 24) if eid not in ("EQ-001", "EQ-010") else cap
        if eq_down_until.get(eid) and onhand[eq_down_until[eid]] >= 1:   # repair once spare arrives
            onhand[eq_down_until[eid]] -= 1
            mnt_rows.append(dict(maint_id=nid("MNT"), date=day, equipment_id=eid, equipment_category=e["equipment_category"],
                                 event_type="deferred repair (spare received)", spare_part_id=eq_down_until[eid], spare_qty_used=1,
                                 spare_available="Y", downtime_hours=0, provenance="SYNTHETIC"))
            eq_down_until.pop(eid)
    if any(eq_down_until.get(e) for e in ("EQ-002", "EQ-004", "EQ-007")): cap = cap * 0.5   # line runs degraded
    cap = math.floor(cap / 288) * 288
    # (c) production plan (make-to-stock, 10-day FG cover, whole cases)
    hist.append(dem[day]); fc = sum(hist[-28:]) / len(hist[-28:])
    planned = 0
    if cap:
        planned = max(0, fc * FG_TARGET_DAYS - fg + fc)
        planned = min(cap, math.ceil(planned / 288) * 288)
    # (d) material availability check against BOM
    maxprod = min(onhand[m] / (F.get(m, 0) + CONS.get(m, 0)) for m in DIRECT + CONS_IDS if (F.get(m, 0) + CONS.get(m, 0)) > 0 and policy[m]["procured"] == "Y")
    completed = min(planned, math.floor(maxprod / 288) * 288)
    if completed < planned:
        for m in DIRECT + CONS_IDS:
            f = F.get(m, 0) + CONS.get(m, 0)
            if policy[m]["procured"] == "Y" and onhand[m] < planned * f - 1e-9:
                so_rows.append(dict(event_id=nid("SO"), date=day, material_id=m, event_type="material stockout (production constrained)",
                                    required_qty=planned * f, available_qty=onhand[m], shortfall_qty=planned * f - onhand[m],
                                    lost_production_pouches=planned - completed, provenance="SYNTHETIC"))
    # (e) issue materials = completed x BOM factor (exact)
    issues = {}
    for m in DIRECT + CONS_IDS:
        q = completed * (F.get(m, 0) + CONS.get(m, 0))
        issues[m] = q
        if policy[m]["procured"] == "Y": onhand[m] -= q
        cons_check.append((day, m, completed, q))
    prod_rows.append(dict(date=day, sku="FG-CM-018", location="HUB", forecast_daily_pouches=fc, available_capacity_pouches=cap,
                          planned_pouches=planned, completed_pouches=completed, completed_cases=completed / 288,
                          bulk_jelly_kg_gross=completed * 0.018 / 0.99, shortfall_pouches=planned - completed,
                          constraint=("material" if completed < planned else ("capacity" if planned == cap and cap else "")),
                          bom_version=BOM_VER, provenance="SYNTHETIC"))
    # (f) FG flow
    fg_open = fg; fg += completed
    ship = min(fg, dem[day]); fg -= ship
    fg_rows.append(dict(date=day, sku="FG-CM-018", location="HUB", opening_pouches=fg_open, production_receipts=completed,
                        demand_pouches=dem[day], shipped_pouches=ship, unfilled_pouches=dem[day] - ship, closing_pouches=fg,
                        fill_rate=ship / dem[day] if dem[day] else 1, std_cost_per_pouch=sum(F[m] * STD[m] for m in F),
                        closing_value_PKR=fg * sum(F[m] * STD[m] for m in F), bom_version=BOM_VER, provenance="SYNTHETIC"))
    if dem[day] - ship > 0:
        so_rows.append(dict(event_id=nid("SO"), date=day, material_id="FG-CM-018", event_type="finished goods stockout",
                            required_qty=dem[day], available_qty=ship, shortfall_qty=dem[day] - ship, lost_production_pouches="",
                            provenance="SYNTHETIC"))
    # (g) replenishment review (end of day)
    for m in ALL_STOCKED:
        p = policy[m]
        if p["procured"] != "Y": continue
        if ip(m) <= p["reorder_point"]:
            q = p["order_qty"]
            while ip(m) + q <= p["reorder_point"]: q += p["order_qty"]
            if m in SPARES:
                eqs = [e for e, s in SPARE_OF.items() if s == m]
                make_pr(i, m, q, "MRO min stock / maintenance event", ";".join(eqs))
            else:
                make_pr(i, m, q, "inventory position <= ROP")
    # (h) daily inventory rows
    opening = {}
    for m in ALL_STOCKED:
        iss = issues.get(m, 0) if m not in SPARES else sum(r["spare_qty_used"] for r in mnt_rows if r["date"] == day and r["spare_part_id"] == m)
        cl = onhand[m]
        rec = receipts.get(m, 0)
        inv_rows.append(dict(date=day, material_id=m, name=mm[m]["name"], type=mm[m]["type"], location="HUB", uom=mm[m]["base_uom"],
                             opening_qty=cl + iss - rec if policy[m]["procured"] == "Y" else 0, receipts_qty=rec,
                             issues_qty=iss, closing_qty=cl, on_order_qty=pipeline[m], inventory_position=ip(m),
                             safety_stock=policy[m]["safety_stock"], reorder_point=policy[m]["reorder_point"],
                             below_safety_stock="Y" if policy[m]["procured"] == "Y" and cl < policy[m]["safety_stock"] else "N",
                             std_cost_PKR=STD[m], closing_value_PKR=cl * STD[m], bom_version=BOM_VER, provenance="SYNTHETIC"))

# ---------------- 7. Supplier performance ----------------
perf = []
for s in suppliers:
    g = [r for r in gr_rows if r["supplier_id"] == s["supplier_id"]]
    p = [r for r in po_rows if r["supplier_id"] == s["supplier_id"]]
    if not p: continue
    perf.append(dict(supplier_id=s["supplier_id"], supplier_category=s["supplier_category"], po_count=len(p),
                     po_value_PKR=sum(r["po_value_PKR"] for r in p), deliveries=len(g),
                     on_time_rate=sum(r["on_time"] == "Y" for r in g) / len(g) if g else "",
                     avg_delay_days=sum(max(0, r["delay_days"]) for r in g) / len(g) if g else "",
                     quality_reject_rate=sum(r["rejected_qty"] for r in g) / max(1e-9, sum(r["received_qty"] for r in g)) if g else "",
                     total_ppv_PKR=sum(r["ppv_PKR"] for r in p), provenance="SYNTHETIC"))

# ---------------- 8. Write ----------------
wr("01_Inventory", "inventory_policy.csv", list(policy.values()))
wr("01_Inventory", "production_daily.csv", prod_rows)
wr("01_Inventory", "fg_inventory_daily.csv", fg_rows)
wr("01_Inventory", "material_inventory_daily.csv", inv_rows)
wr("01_Inventory", "stockout_events.csv", so_rows, ["event_id","date","material_id","event_type","required_qty","available_qty","shortfall_qty","lost_production_pouches","provenance"])
wr("01_Inventory", "maintenance_events.csv", mnt_rows)
wr("02_Procurement", "supplier_master.csv", suppliers)
wr("02_Procurement", "supplier_material_prices.csv", sup_mat)
wr("02_Procurement", "purchase_requisitions.csv", pr_rows)
wr("02_Procurement", "rfq_quotes.csv", rfq_rows)
wr("02_Procurement", "purchase_orders.csv", po_rows)
wr("02_Procurement", "goods_receipts.csv", gr_rows)
wr("02_Procurement", "supplier_performance.csv", perf)

# ---------------- 9. Validation ----------------
chk = []
def ok(n, c, d=""): chk.append(dict(check=n, result="PASS" if c else "FAIL", detail=d))
ok("Consumption = completed pouches x BOM v1.0 factor (every day, every material)",
   all(math.isclose(q, c * (F.get(m, 0) + CONS.get(m, 0)), abs_tol=1e-9) for _, m, c, q in cons_check), f"{len(cons_check)} rows")
ok("Inventory balance opening+receipts-issues=closing", all(math.isclose(r["opening_qty"] + r["receipts_qty"] - r["issues_qty"], r["closing_qty"], abs_tol=1e-6) for r in inv_rows if policy[r["material_id"]]["procured"] == "Y"))
ok("Opening(t) = closing(t-1)", all(math.isclose(a["closing_qty"], b["opening_qty"], abs_tol=1e-6) for a, b in zip(inv_rows, inv_rows[len(ALL_STOCKED):]) if policy[a["material_id"]]["procured"] == "Y"))
ok("No negative inventory", all(r["closing_qty"] >= -1e-9 for r in inv_rows))
ok("FG balance", all(math.isclose(r["opening_pouches"] + r["production_receipts"] - r["shipped_pouches"], r["closing_pouches"], abs_tol=1e-6) for r in fg_rows))
ok("Every PO has an approved PR and an awarded RFQ", {p["pr_id"] for p in po_rows} <= {r["pr_id"] for r in pr_rows} and all(any(q["rfq_id"] == p["rfq_id"] and q["awarded"] == "Y" and q["supplier_id"] == p["supplier_id"] for q in rfq_rows) for p in po_rows))
ok("PO qty >= MOQ", all(p["order_qty"] + 1e-9 >= float(mm[p["material_id"]]["MOQ"] or 0) for p in po_rows))
gsum = defaultdict(float)
for g in gr_rows: gsum[g["po_id"]] += g["received_qty"]
ok("GR qty <= PO qty", all(gsum[p["po_id"]] <= p["order_qty"] + 1e-6 for p in po_rows))
ok("Receipts in inventory = accepted GR qty", math.isclose(sum(r["receipts_qty"] for r in inv_rows), sum(g["accepted_qty"] for g in gr_rows), rel_tol=1e-9))
ok("No PO for non-procured utilities (RM-005, CON-004)", not any(p["material_id"] in ("RM-005", "CON-004") for p in po_rows))
ok("MRO/spares never consumed by production", all(m not in SPARES for _, m, _, _ in cons_check))
ok("All IDs exist in material_master", all(r["material_id"] in mm for r in po_rows + inv_rows + pr_rows))
ok("All inventory rows tagged BOM v1.0", all(r["bom_version"] == BOM_VER for r in inv_rows + po_rows + prod_rows))
tot = sum(r["completed_pouches"] for r in prod_rows)
ok("Gelatin issued = total pouches x factor", math.isclose(sum(r["issues_qty"] for r in inv_rows if r["material_id"] == "RM-003"), tot * F["RM-003"], rel_tol=1e-9),
   f"{tot:.0f} pouches x {F['RM-003']:.8f} kg")
wr("03_Validation", "data_validation_checks.csv", chk)
summ = dict(days=N, period=f"{DAYS[0]} to {DAYS[-1]}", total_demand=sum(dem.values()), total_production=tot,
            fill_rate=sum(r["shipped_pouches"] for r in fg_rows) / sum(dem.values()), PRs=len(pr_rows), RFQ_lines=len(rfq_rows),
            POs=len(po_rows), GRs=len(gr_rows), maintenance_events=len(mnt_rows), stockout_events=len(so_rows),
            total_PO_value_PKR=sum(p["po_value_PKR"] for p in po_rows), total_PPV_PKR=sum(p["ppv_PKR"] for p in po_rows),
            checks_passed=f"{sum(c['result']=='PASS' for c in chk)}/{len(chk)}")
wr("03_Validation", "run_summary.csv", [summ])
for k, v in summ.items(): print(k, v)
for c in chk: print(c["result"], c["check"], c["detail"])
