"""Chili Mili (Candyland, Ismail Industries Ltd) - Source-to-Pay synthetic dataset, BOM v1.0.
IBA Karachi MGT-353 academic model. SYNTHETIC - not IIL procurement records.

python -I generate_s2p.py <v1_root> <out_dir>
  v1_root = folder with 00_BOM_v1.0/ and 01_Inventory/production_daily.csv (BOM v1.0 dataset)
Seed 42 (numpy + random). Horizon 2024-07-01 .. 2026-06-28 (104 weeks).
"""
import sys, os, math, random, datetime as dt
import numpy as np, pandas as pd

SEED = 42; random.seed(SEED); rng = np.random.default_rng(SEED)
V1, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
BOMV = "1.0"; START = dt.date(2024, 7, 1); END = dt.date(2026, 6, 28); CUTOFF = END
WEEKS = [START + dt.timedelta(weeks=i) for i in range(104)]
CM_SHARE = 0.15          # ASSUMED Chili Mili share of shared-material volume (10-25%)
ESC = 0.06               # ASSUMED annual price escalation (3-10%)
GST = 0.18               # REAL standard sales tax
def die(msg): raise SystemExit("STOP - key mapping missing: " + msg)

# ---------------- masters from BOM v1.0 ----------------
B = os.path.join(V1, "00_BOM_v1.0")
bl = pd.read_csv(os.path.join(B, "bom_lines.csv")); mm = pd.read_csv(os.path.join(B, "material_master.csv"))
links = pd.read_csv(os.path.join(B, "equipment_material_links.csv")); eqm = pd.read_csv(os.path.join(B, "equipment_master.csv"))
if (bl.version.astype(str) != BOMV).any(): die("bom_lines not v1.0")
ASSY = {"FG-CM-CASE", "FG-CM-BOX", "FG-CM-018", "SFG-JELLY"}
def explode(p, q, acc):
    for _, l in bl[bl.parent_sku == p].iterrows():
        if l.component_id in ASSY: explode(l.component_id, q * l.gross_usage, acc)
        else: acc[l.component_id] = acc.get(l.component_id, 0) + q * l.gross_usage
    return acc
FACT = explode("FG-CM-CASE", 1 / 288, {})
CONS = {r.material_id: r.quantity / 1000 for r in links[links.link_type == "consumable"].itertuples()}
bomc = bl[~bl.component_id.isin(ASSY)][["bom_id", "version", "parent_sku", "component_id", "component_name", "level", "component_type", "gross_usage", "component_uom"]].copy()
bomc.insert(0, "bom_component_id", [f"BC-{r.bom_id}-{r.component_id}" for r in bomc.itertuples()])
bomc["gross_factor_per_pouch"] = bomc.component_id.map(FACT)
BCID = dict(zip(bomc.component_id, bomc.bom_component_id))
M = mm.set_index("material_id")
STD = M.unit_cost_PKR.fillna(0).to_dict()
IMPORTED = {"RM-003", "RM-010", "RM-011", "RM-013", "SP-001", "SP-007", "SP-008", "SP-010"}
CRIT = {"RM-001": "A", "RM-002": "A", "RM-003": "A", "PKG-001": "A", "PKG-002": "A", "PKG-003": "B"}
DIRECT = [m for m in FACT if M.loc[m, "procured"] == "Y"]
CONSP = [m for m in CONS if M.loc[m, "procured"] == "Y"]
SPARES = sorted(M[M.type == "MRO"].index)
for m in DIRECT + CONSP + SPARES:
    if m not in M.index: die(m)
dim_material = mm.copy()
dim_material["import_flag"] = dim_material.material_id.isin(IMPORTED).map({True: "Y", False: "N"})
dim_material["criticality_class"] = dim_material.material_id.map(lambda m: CRIT.get(m, "C" if m.startswith("CON") else ("A" if m in ("SP-001", "SP-007", "SP-010") else "B")))
dim_material["bom_component_id"] = dim_material.material_id.map(BCID)
dim_material["hs_code_assumed"] = dim_material.type.map({"ingredient": "17/35/29xx", "packaging": "39/48xx", "consumable": "34/38xx", "MRO": "84/85xx"})
dim_material["bom_version"] = BOMV

dim_plant = pd.DataFrame([dict(plant_id="PLT-HUB", plant_name="Candyland confectionery unit, H.I.T.E. Hub (unit INFERRED)", city="Hub", province="Balochistan", role="manufacturing", provenance="REAL: IIL units at H.I.T.E. Hub (export catalogue); unit used for Chili Mili INFERRED"),
                          dict(plant_id="WH-KHI", plant_name="Karachi import receiving / port warehouse", city="Karachi", province="Sindh", role="import consolidation", provenance="ILLUSTRATIVE")])
dim_equipment = eqm.copy(); dim_equipment["critical_flag"] = dim_equipment.equipment_id.isin(["EQ-002", "EQ-004", "EQ-007"]).map({True: "Y", False: "N"})
dim_equipment["mtbf_days_assumed"] = rng.integers(60, 240, len(eqm)); dim_equipment["plant_id"] = "PLT-HUB"

# ---------------- FX (ASSUMED path, anchored to REAL 2026 SBP levels ~278-280) ----------------
days = pd.date_range(START - dt.timedelta(days=120), END + dt.timedelta(days=120))
t = np.arange(len(days)); fx = 278.2 + 1.2 * np.sin(t / 90) + np.cumsum(rng.normal(0, .05, len(t)))
fx = np.clip(fx, 276, 290)
dim_fx = pd.DataFrame(dict(date=days.date, currency="USD", pkr_per_unit=fx.round(4), source_tag="ASSUMED path; anchored to SBP 2026 M2M ~277.7-279.6 (REAL)"))
FX = dict(zip(dim_fx.date, dim_fx.pkr_per_unit))
fxd = lambda d: FX[min(max(d, days[0].date()), days[-1].date())]

# ---------------- suppliers ----------------
SUPCAT = {"RM-001": "Glucose", "RM-002": "Sugar", "RM-003": "Gelatin", "RM-004": "Starch", "RM-006": "Acidulants", "RM-007": "Acidulants", "RM-008": "Acidulants",
          "RM-009": "Spices", "RM-010": "Flavours", "RM-011": "Colours", "RM-012": "Fats", "RM-013": "Vitamins", "PKG-001": "Flexible film",
          "PKG-002": "Board packaging", "PKG-003": "Corrugated", "PKG-004": "Packaging sundries", "PKG-005": "Packaging sundries"}
for m in CONSP: SUPCAT[m] = "Hygiene & consumables" if m != "CON-007" else "Starch"
for m in SPARES: SUPCAT[m] = "Imported OEM spares" if m in IMPORTED else "Local spares & MRO"
COUNTRIES = ["China", "Germany", "India", "Turkey", "UAE", "Netherlands", "Italy"]
sup = []; sid = 0; CATSUP = {}
for cat in sorted(set(SUPCAT.values())):
    mats = [m for m, c in SUPCAT.items() if c == cat]
    intl = any(m in IMPORTED for m in mats)
    n = 3
    for k in range(n):
        sid += 1; s = f"SUP-{sid:03d}"
        is_int = intl and (k < 2 or cat == "Imported OEM spares")
        rel = (cat == "Flexible film" and k == 0)
        sup.append(dict(supplier_id=s, supplier_name=("Astro Films (IIL related party - ASSUMED use)" if rel else f"{cat} Supplier {chr(65+k)} (synthetic)"),
                        origin="INT" if is_int else "DOM", country=random.choice(COUNTRIES) if is_int else "Pakistan",
                        city="" if is_int else random.choice(["Karachi", "Lahore", "Faisalabad", "Hub"]), currency="USD" if is_int else "PKR",
                        category=cat, payment_terms=("LC at sight" if is_int and k == 0 else ("30% advance / 70% CAD" if is_int else random.choice(["Net 30", "Net 45", "Net 60", "2/10 Net 30"]))),
                        incoterm=random.choice(["FOB", "CFR Karachi", "CIF Karachi"]) if is_int else "DAP Hub",
                        related_party_flag="Y" if rel else "N", risk_tier=random.choice(["Low", "Medium", "High"]),
                        on_time_prob=round(rng.uniform(.88, .985), 3), partial_prob=round(rng.uniform(.03, .12), 3), defect_prob=round(rng.uniform(.005, .035), 4),
                        invoice_error_prob=round(rng.uniform(.01, .05), 3), start_date=str(START - dt.timedelta(days=int(rng.integers(200, 3000)))),
                        provenance="SYNTHETIC (seed 42)"))
        CATSUP.setdefault(cat, []).append(s)
dim_supplier = pd.DataFrame(sup); S = dim_supplier.set_index("supplier_id")
def terms_days(t): return {"Net 30": 30, "Net 45": 45, "Net 60": 60, "2/10 Net 30": 30, "LC at sight": 0, "30% advance / 70% CAD": 0}[t]

# ---------------- demand basis ----------------
prod = pd.read_csv(os.path.join(V1, "01_Inventory", "production_daily.csv"), parse_dates=["date"])
prod = prod[(prod.date.dt.date >= START) & (prod.date.dt.date <= END)]
prod["wk"] = prod.date.dt.date.map(lambda d: d - dt.timedelta(days=d.weekday()))
wprod = prod.groupby("wk").completed_pouches.sum().reindex(WEEKS, fill_value=0)
FAMILIES = {"OTH-JELLY": 0.30, "OTH-HARD": 0.22, "OTH-LOLLY": 0.15, "OTH-TOFFEE": 0.15, "OTH-GUM": 0.10, "OTH-ECLAIR": 0.08}
USES = {"OTH-JELLY": set(DIRECT), "OTH-HARD": {"RM-001", "RM-002", "RM-006", "RM-011", "RM-010", "PKG-001", "PKG-002", "PKG-003", "PKG-004", "PKG-005"},
        "OTH-LOLLY": {"RM-001", "RM-002", "RM-006", "RM-011", "PKG-001", "PKG-002", "PKG-003", "PKG-004", "PKG-005"},
        "OTH-TOFFEE": {"RM-001", "RM-002", "RM-012", "PKG-001", "PKG-002", "PKG-003", "PKG-004", "PKG-005"},
        "OTH-GUM": {"RM-002", "RM-010", "RM-011", "PKG-001", "PKG-002", "PKG-003", "PKG-004", "PKG-005"},
        "OTH-ECLAIR": {"RM-001", "RM-002", "RM-012", "RM-004", "PKG-001", "PKG-002", "PKG-003", "PKG-004", "PKG-005"}}

# ---------------- RFQ cycles -> contracts (direct + consumables) ----------------
CYCLES = [START + dt.timedelta(days=182 * i) for i in range(4)]
rfq_h, rfq_b, rfq_a, contracts, bid_ev = [], [], [], [], []; CONTRACT = {}
def esc(d): return (1 + ESC) ** ((d - START).days / 365)
for ci, cd in enumerate(CYCLES):
    for m in DIRECT + CONSP:
        cat = SUPCAT[m]; rid = f"RFQ-{ci+1}-{m}"
        rfq_h.append(dict(rfq_id=rid, rfq_type="annualised blanket (6-month)", material_id=m, bom_component_id=BCID.get(m, ""), bom_version=BOMV,
                          issue_date=str(cd - dt.timedelta(days=21)), close_date=str(cd - dt.timedelta(days=10)), suppliers_invited=len(CATSUP[cat]),
                          baseline_price_PKR=round(STD[m] * esc(cd) * 1.04, 4), buyer=random.choice(["Buyer-RM1", "Buyer-RM2", "Buyer-PKG1"]), status="awarded",
                          sourcing_method="competitive RFQ" if len(CATSUP[cat]) > 1 else "single source"))
        bids = []
        for s in CATSUP[cat]:
            if rng.random() < .1 and len(bids) >= 1: continue
            p_pkr = STD[m] * esc(cd) * rng.uniform(.93, 1.10) * (1.03 if S.loc[s, "origin"] == "INT" else 1)
            cur = S.loc[s, "currency"]; p_doc = p_pkr / fxd(cd) if cur == "USD" else p_pkr
            lead = int(M.loc[m, "lead_low_days"]) + int(rng.integers(0, max(1, int(M.loc[m, "lead_high_days"] - M.loc[m, "lead_low_days"]) + 1))) + (30 if cur == "USD" else 0)
            tech = float(np.clip(100 * (0.55 * S.loc[s, "on_time_prob"] + 0.45 * (1 - 8 * S.loc[s, "defect_prob"])) + rng.normal(0, 3) - 0.08 * lead, 40, 100))
            bids.append(dict(bid_id=f"BID-{rid}-{s}", rfq_id=rid, supplier_id=s, bid_date=str(cd - dt.timedelta(days=int(rng.integers(11, 20)))),
                             currency=cur, bid_price_doc=round(p_doc, 6), fx_rate=fxd(cd), bid_price_PKR=round(p_pkr, 4), bid_lead_days=lead,
                             bid_moq=float(M.loc[m, "MOQ"] or 0), _tech=tech))
        pmin = min(b["bid_price_PKR"] for b in bids)
        for b in bids:
            comm = 100 * pmin / b["bid_price_PKR"]; b["_comm"] = comm; b["_w"] = 0.4 * b["_tech"] + 0.6 * comm
        bids.sort(key=lambda b: -b["_w"]); w = bids[0]
        for r, b in enumerate(bids, 1):
            rfq_b.append({k: v for k, v in b.items() if not k.startswith("_")})
            bid_ev.append(dict(evaluation_id=f"EVL-{b['bid_id']}", bid_id=b["bid_id"], rfq_id=rid, supplier_id=b["supplier_id"], technical_score=round(b["_tech"], 1),
                               commercial_score=round(b["_comm"], 1), technical_weight=0.4, commercial_weight=0.6, weighted_score=round(b["_w"], 2), rank=r,
                               technically_qualified="Y" if b["_tech"] >= 60 else "N", evaluator=random.choice(["QA + Procurement panel", "Procurement panel"]),
                               evaluation_date=str(cd - dt.timedelta(days=9))))
        avg = np.mean([b["bid_price_PKR"] for b in bids])
        base = rfq_h[-1]["baseline_price_PKR"]
        disc = 0.02 if S.loc[w["supplier_id"], "payment_terms"] == "2/10 Net 30" else 0
        rfq_h[-1]["bids_received"] = len(bids)
        vdisc = float(rng.choice([0, 0.01, 0.015, 0.02, 0.03]))   # ASSUMED agreed volume discount
        cid = f"CON-{ci+1}-{m}"
        rfq_a.append(dict(award_id=f"AWD-{rid}", rfq_id=rid, bid_id=w["bid_id"], supplier_id=w["supplier_id"], award_date=str(cd - dt.timedelta(days=7)),
                          awarded_price_PKR=w["bid_price_PKR"], avg_bid_price_PKR=round(avg, 4), baseline_price_PKR=base,
                          savings_per_unit_vs_baseline_PKR=round(base - w["bid_price_PKR"], 4), savings_method="baseline = prior std x escalation x 1.04 (DERIVED)"))
        contracts.append(dict(contract_id=cid, award_id=f"AWD-{rid}", supplier_id=w["supplier_id"], material_id=m, contract_type="blanket",
                              start_date=str(cd), end_date=str(cd + dt.timedelta(days=181)), currency=w["currency"], agreed_price_doc=w["bid_price_doc"],
                              agreed_price_PKR=w["bid_price_PKR"], early_pay_discount_pct=disc, volume_discount_pct=vdisc, volume_tier_qty=None, price_escalation_pct_pa=ESC * 100,
                              committed_qty=None, lead_days=w["bid_lead_days"], status="expired" if ci < 3 else "active"))
        CONTRACT[(ci, m)] = contracts[-1]

# ---------------- PR / PO generation ----------------
pr_h, pr_l, pr_ap, po_h, po_l, po_ap = [], [], [], [], [], []
ship, grn, qi, ncr, capa, inv_h, inv_l, notes, pay, alloc = [], [], [], [], [], [], [], [], [], []
grn_h, comms, twm = [], [], []; SHIPK = {}
cnt = {}
def nid(p, w=7): cnt[p] = cnt.get(p, 0) + 1; return f"{p}-{cnt[p]:0{w}d}"
PAIRS = []; TARGET_LINES = 10000
lines_wk = []   # (week, material, qty, demand_source, family, equipment_id, maint_id, dept)
for wi, wk in enumerate(WEEKS):
    for m in DIRECT:
        q = wprod.iloc[wi] * FACT[m]
        if q > 0: lines_wk.append((wk, m, q, "CHILI_MILI", "FG-CM-018", "", "", "Production Planning"))
    for m in CONSP:
        q = wprod.iloc[wi] * CONS[m]
        if q > 0 and wi % 4 == 0: lines_wk.append((wk, m, wprod.iloc[wi:wi + 4].sum() * CONS[m], "CHILI_MILI", "FG-CM-018", next(iter(links[links.material_id == m].equipment_id)), "", "Production Planning"))
    for fam, share in FAMILIES.items():
        for m in DIRECT:
            if m in USES[fam] and rng.random() < .93:
                base = wprod.iloc[wi] * FACT[m] * (1 - CM_SHARE) / CM_SHARE
                usew = share / sum(FAMILIES[f] for f in FAMILIES if m in USES[f])
                q = base * usew * rng.lognormal(0, .25)
                n = 2 if CRIT.get(m) == "A" else 1          # twice-weekly call-offs for A-class (ASSUMED)
                if q <= 0: continue
                for k in range(n):
                    lines_wk.append((wk + dt.timedelta(days=3 * k), m, q / n, "OTHER_CANDYLAND", fam, "", "", "Production Planning"))
                if n == 2: PAIRS.append(len(lines_wk) - 2)
# MRO: maintenance events from v1.0 + plant-wide MRO
mnt = pd.read_csv(os.path.join(V1, "01_Inventory", "maintenance_events.csv"), parse_dates=["date"])
mnt = mnt[(mnt.date.dt.date >= START) & (mnt.date.dt.date <= END) & (mnt.spare_qty_used > 0)]
for r in mnt.itertuples():
    lines_wk.append((r.date.date(), r.spare_part_id, 1.0, "CHILI_MILI_MRO", "", r.equipment_id, r.maint_id, "Maintenance"))
for wk in WEEKS:
    for _ in range(rng.poisson(6)):
        sp = random.choice(SPARES); e = random.choice(list(dim_equipment.equipment_id))
        lines_wk.append((wk + dt.timedelta(days=int(rng.integers(0, 6))), sp, float(rng.integers(1, 4)), "PLANT_MRO", "", e, "", "Maintenance"))

# exact PO-line target: merge selected twice-weekly OTHER call-off pairs into one weekly call-off (quantity preserved)
excess = len(lines_wk) - TARGET_LINES
if excess < 0 or excess > len(PAIRS): die(f"cannot reach {TARGET_LINES} lines (have {len(lines_wk)}, mergeable {len(PAIRS)})")
drop = set()
for i in rng.choice(PAIRS, excess, replace=False):
    a, b = lines_wk[i], lines_wk[i + 1]
    lines_wk[i] = (a[0], a[1], a[2] + b[2]) + a[3:]; drop.add(i + 1)
lines_wk = [x for j, x in enumerate(lines_wk) if j not in drop]
assert len(lines_wk) == TARGET_LINES

hdr_key = {}
for (wk, m, q, src, fam, eq, mid, dept) in lines_wk:
    is_mro = m in SPARES
    if is_mro:
        # spot buy: RFQ for each (simplified 2 quotes), supplier from category
        ci = None; cand = CATSUP[SUPCAT[m]]; s = random.choice(cand)
        cur = S.loc[s, "currency"]; lead = int(rng.integers(int(M.loc[m, "lead_low_days"]), int(M.loc[m, "lead_high_days"]) + 1)) + (20 if cur == "USD" else 0)
        price_pkr = STD[m] * esc(wk) * rng.uniform(.95, 1.15); cid = ""
    else:
        ci = min(3, (wk - START).days // 182); c = CONTRACT[(ci, m)]; s = c["supplier_id"]; cur = c["currency"]; lead = c["lead_days"]; cid = c["contract_id"]
        price_pkr = None
        if rng.random() < 0.04:   # ASSUMED 4% off-contract (maverick) buying
            alts = [x for x in CATSUP[SUPCAT[m]] if x != s]
            s = random.choice(alts); cur = S.loc[s, "currency"]; cid = ""
            price_pkr = c["agreed_price_PKR"] * rng.uniform(1.03, 1.10)
    req_by = wk + dt.timedelta(days=0 if is_mro else 7)
    pr_date = (wk if is_mro else req_by - dt.timedelta(days=lead + int(rng.integers(5, 12))))
    pr_date = max(pr_date, START - dt.timedelta(days=60))
    key = (dept, pr_date - dt.timedelta(days=pr_date.weekday()))
    if key not in hdr_key:
        pid = nid("PR"); hdr_key[key] = pid
        pr_h.append(dict(pr_id=pid, plant_id="PLT-HUB", requesting_department=dept, created_date=str(pr_date), priority="High" if is_mro else "Normal", status="approved"))
        lvls = [("Section head", 1)] + ([("Plant manager", 2)] if dept == "Maintenance" else [])
        for role, lv in lvls:
            pr_ap.append(dict(pr_approval_id=nid("PRA"), pr_id=pid, approval_level=lv, approver_role=role, decision="approved", decision_date=str(pr_date + dt.timedelta(days=lv - 1 + int(rng.integers(0, 2))))))
    pid = hdr_key[key]
    prl = nid("PRL")
    if m in DIRECT: q = max(q, 0)
    uom = M.loc[m, "base_uom"]
    if uom == "pcs": q = math.ceil(q)
    q = round(q, 3)
    pr_l.append(dict(pr_line_id=prl, pr_id=pid, material_id=m, bom_component_id=BCID.get(m, "") if src == "CHILI_MILI" else "", bom_version=BOMV if src.startswith("CHILI") else "",
                     demand_source=src, product_family=fam, equipment_id=eq, maint_event_id=mid, requested_qty=q, uom=uom, required_by_date=str(req_by),
                     pr_line_date=str(pr_date)))
    appr = pr_date + dt.timedelta(days=int(rng.integers(0, 3)))
    po_date = appr + dt.timedelta(days=int(rng.integers(1, 4)))
    if po_date > CUTOFF:   # nothing is issued after the data cut-off
        po_date = CUTOFF; appr = min(appr, po_date - dt.timedelta(days=1)); pr_date = min(pr_date, appr)
        pr_l[-1]["pr_line_date"] = str(pr_date)
    pk = (s, po_date)
    if pk not in hdr_key:
        po = nid("PO"); hdr_key[pk] = po
        po_h.append(dict(po_id=po, supplier_id=s, plant_id="WH-KHI" if cur == "USD" else "PLT-HUB", po_type="MRO spot" if is_mro else "contract release",
                         created_date=str(po_date - dt.timedelta(days=1)), approved_date=str(po_date), issue_date=str(po_date), currency=cur, fx_rate_at_po=fxd(po_date) if cur == "USD" else 1.0,
                         payment_terms=S.loc[s, "payment_terms"], incoterm=S.loc[s, "incoterm"], buyer=random.choice(["Buyer-RM1", "Buyer-RM2", "Buyer-PKG1", "Buyer-MRO1"])))
    po = hdr_key[pk]
    fxr = fxd(po_date)
    if price_pkr is None:
        price_doc = c["agreed_price_doc"] * (1 + rng.normal(0, .004)); price_pkr = price_doc * fxr if cur == "USD" else price_doc
    else:
        price_doc = price_pkr / fxr if cur == "USD" else price_pkr
    if cur == "PKR": fxr = 1.0
    price_doc = round(price_doc, 4 if cur == "PKR" else 6); price_pkr = round(price_doc * fxr, 4)
    disc = CONTRACT[(ci, m)]["early_pay_discount_pct"] if (ci is not None and cid) else 0
    base_ref = None if ci is None else CONTRACT[(ci, m)]["contract_id"]
    pol = nid("POL")
    lead_eff = lead + int(rng.integers(-1, 2))
    prom = po_date + dt.timedelta(days=max(1, lead_eff))
    po_l.append(dict(po_line_id=pol, po_id=po, pr_line_id=prl, contract_id=cid, material_id=m, bom_component_id=pr_l[-1]["bom_component_id"], bom_version=pr_l[-1]["bom_version"],
                     demand_source=src, product_family=fam, equipment_id=eq, ordered_qty=q, uom=uom, unit_price_doc=round(price_doc, 6), currency=cur, fx_rate=fxr,
                     unit_price_PKR=price_pkr, line_value_PKR=round(price_pkr * q, 2), standard_cost_PKR=STD[m], ppv_PKR=round((price_pkr - STD[m]) * q, 2),
                     early_pay_discount_pct=disc, tax_pct=GST, promised_date=str(prom), required_by_date=str(req_by),
                     list_price_doc=round(price_doc, 6), agreed_volume_discount_pct=0.0, promised_lead_days=(prom - po_date).days,
                     contract_compliance=("N/A (MRO spot)" if is_mro else ("Y" if cid else "N - off-contract")), reference_contract_id=base_ref or "",
                     sourcing_method=("spot 3-quote" if is_mro and price_pkr * q > 100000 else ("spot direct" if is_mro else ("contract release" if cid else "spot off-contract")))))
    pr_l[-1]["pr_line_approval_date"] = str(appr)

# agreed volume discount: lines at/above contract tier qty get the discount on PO price
_pl = pd.DataFrame(po_l); tiers = _pl[_pl.contract_id != ""].groupby("contract_id").ordered_qty.quantile(0.6).to_dict()
CT = {c["contract_id"]: c for c in contracts}
for c in contracts: c["volume_tier_qty"] = round(tiers.get(c["contract_id"], 0), 3)
for l in po_l:
    c = CT.get(l["contract_id"])
    if c and c["volume_discount_pct"] > 0 and l["ordered_qty"] >= c["volume_tier_qty"]:
        d_ = c["volume_discount_pct"]; l["agreed_volume_discount_pct"] = d_
        l["unit_price_doc"] = round(l["list_price_doc"] * (1 - d_), 6 if l["currency"] == "USD" else 4)
        l["unit_price_PKR"] = round(l["unit_price_doc"] * l["fx_rate"], 4)
        l["line_value_PKR"] = round(l["unit_price_PKR"] * l["ordered_qty"], 2); l["ppv_PKR"] = round((l["unit_price_PKR"] - l["standard_cost_PKR"]) * l["ordered_qty"], 2)
AWB = {a["award_id"]: a for a in rfq_a}
for l in po_l:
    rc = CT.get(l["reference_contract_id"])
    l["baseline_price_PKR"] = AWB[rc["award_id"]]["baseline_price_PKR"] if rc else None
    l["negotiated_price_PKR"] = rc["agreed_price_PKR"] * (1 - l["agreed_volume_discount_pct"]) if rc else None

# PO approvals by value band
pov = pd.DataFrame(po_l).groupby("po_id").line_value_PKR.sum()
for h in po_h:
    v = pov[h["po_id"]]; levels = [("Procurement manager", 1)] + ([("Head of supply chain", 2)] if v > 2e6 else []) + ([("CFO", 3)] if v > 10e6 else [])
    h["po_value_PKR"] = round(v, 2)
    for role, lv in levels:
        po_ap.append(dict(po_approval_id=nid("POA"), po_id=h["po_id"], approval_level=lv, approver_role=role, decision="approved", decision_date=h["approved_date"]))
POH = {h["po_id"]: h for h in po_h}

# ---------------- shipments / GRN / quality ----------------
DEFECTS = {"ingredient": ["Moisture above spec", "Foreign matter detected", "COA missing / mismatched", "Bloom strength below spec", "Colour off-shade"],
           "packaging": ["Print registration off", "Seal strength low", "Wrong artwork version", "Carton crush / ECT below spec", "Roll core damaged"],
           "consumable": ["Wrong concentration", "Leaking containers"], "MRO": ["Wrong part number", "Dimension out of tolerance", "Damaged in transit"]}
RESP = ["Supplier accepted, replacement shipped", "Supplier disputed, joint retest agreed", "Supplier accepted, credit note issued", "Awaiting supplier response"]
for l in po_l:
    h = POH[l["po_id"]]; s = h["supplier_id"]; sp = S.loc[s]; typ = M.loc[l["material_id"], "type"]
    prom = dt.date.fromisoformat(l["promised_date"])
    late = rng.random() > sp.on_time_prob
    delay = int(rng.integers(1, 15 if sp.origin == "INT" else 7)) if late else int(rng.integers(-2, 1))
    parts = [1.0]
    if rng.random() < sp.partial_prob and typ != "MRO": f = rng.uniform(.4, .8); parts = [f, 1 - f]
    rem = l["ordered_qty"]; l["_grns"] = []
    for k, p in enumerate(parts):
        d = prom + dt.timedelta(days=delay + k * int(rng.integers(3, 10)))
        if d > CUTOFF or (k == len(parts) - 1 and rng.random() < 0.022):
            continue   # open / pending
        rq = round(l["ordered_qty"] * p, 3) if k < len(parts) - 1 else round(rem, 3)
        if l["uom"] == "pcs": rq = math.floor(rq) if k < len(parts) - 1 else rem
        rem = round(rem - rq, 3)
        po_iss = dt.date.fromisoformat(h["issue_date"])
        if d <= po_iss: d = po_iss + dt.timedelta(days=1)
        skey = (l["po_id"], d)
        if skey not in SHIPK:     # lines of the same PO arriving the same day share one ASN/shipment and one GRN header
            shid = nid("SHP")
            dispatch = max(po_iss, d - dt.timedelta(days=(int(rng.integers(25, 40)) if sp.origin == "INT" else int(rng.integers(1, 3)))))
            cust = max(dispatch, d - dt.timedelta(days=int(rng.integers(1, 3)))) if sp.origin == "INT" else None
            ship.append(dict(shipment_id=shid, asn_no=f"ASN-{s}-{cnt['SHP']:06d}", po_id=l["po_id"], supplier_id=s, asn_date=str(dispatch - dt.timedelta(days=1)), dispatch_date=str(dispatch),
                             mode=("sea" if typ != "MRO" else "air") if sp.origin == "INT" else "road", port="Karachi (KICT/QICT)" if sp.origin == "INT" else "",
                             customs_cleared_date=str(cust) if cust else "", container_no=f"CONT{rng.integers(1e6, 9e6)}" if sp.origin == "INT" and typ != "MRO" else "",
                             expected_arrival_date=str(prom)))
            ghid = nid("GRH"); grn_h.append(dict(grn_header_id=ghid, grn_no=f"GRN/{d.year}/{cnt['GRH']:06d}", shipment_id=shid, po_id=l["po_id"], supplier_id=s,
                                                 plant_id="PLT-HUB", grn_date=str(d), received_by=random.choice(["Stores-1", "Stores-2", "Stores-3"]), vehicle_or_container=ship[-1]["container_no"] or f"TRK-{rng.integers(100, 999)}"))
            SHIPK[skey] = (shid, ghid, grn_h[-1]["grn_no"])
        shid, ghid, gno = SHIPK[skey]
        defect = rng.random() < sp.defect_prob * (1.5 if typ == "packaging" else 1)
        rj = round(rq * rng.uniform(.05, .6), 3) if defect else 0.0
        if l["uom"] == "pcs": rj = math.ceil(rj) if defect else 0
        rj = min(rj, rq)
        gid = nid("GRN")
        grn.append(dict(grn_line_id=gid, grn_header_id=ghid, grn_no=gno, po_line_id=l["po_line_id"], shipment_id=shid, grn_date=str(d), delivery_seq=k + 1,
                        received_qty=rq, accepted_qty=round(rq - rj, 3), rejected_qty=rj, uom=l["uom"], storage_location="RM-STORE" if typ == "ingredient" else ("PKG-STORE" if typ == "packaging" else "MRO-STORE"),
                        batch_no=f"B{d:%y%m}{rng.integers(1000, 9999)}", plant_id="PLT-HUB", material_id=l["material_id"], bom_version=l["bom_version"], demand_source=l["demand_source"]))
        l["_grns"].append(grn[-1])
        qid = nid("QI")
        qi.append(dict(inspection_id=qid, grn_line_id=gid, inspection_date=str(d + dt.timedelta(days=int(rng.integers(0, 2)))), sample_size=int(rng.integers(3, 20)),
                       result="FAIL" if defect else "PASS", defect_code=("D-" + str(rng.integers(100, 999))) if defect else "",
                       defect_narrative=random.choice(DEFECTS[typ]) if defect else ""))
        if defect:
            nn = nid("NCR"); notif = min(CUTOFF, d + dt.timedelta(days=int(rng.integers(1, 4))))
            resp_choice = random.choices(RESP, [.45, .15, .32, .08])[0]
            resp = None if resp_choice.startswith("Awaiting") else notif + dt.timedelta(days=int(rng.integers(2, 15)))
            if resp and resp > CUTOFF: resp, resp_choice = None, RESP[3]
            ack = notif + dt.timedelta(days=int(rng.integers(0, 4)))
            if resp and ack > resp: ack = resp
            ack_ok = ack <= CUTOFF and (resp is not None or rng.random() < .6)
            ncr.append(dict(ncr_id=nn, inspection_id=qid, grn_line_id=gid, supplier_id=s, material_id=l["material_id"], severity=random.choice(["Minor", "Major", "Critical"]),
                            rejected_qty=rj, defect_narrative=qi[-1]["defect_narrative"], supplier_notified_date=str(notif), supplier_acknowledged_date=str(ack) if ack_ok else "",
                            supplier_response_date=str(resp) if resp else "", response_narrative=resp_choice, status="open" if not resp else "responded"))
            if resp:
                due = resp + dt.timedelta(days=30); closed = due - dt.timedelta(days=int(rng.integers(-10, 25)))
                st = "closed - effective" if closed <= CUTOFF and rng.random() < .93 else "open - in progress"
                capa.append(dict(capa_id=nid("CAPA"), ncr_id=nn, root_cause=random.choice(["Process control at supplier", "Raw material variation", "Transport damage", "Documentation error", "Machine setting"]),
                                 corrective_action=random.choice(["Supplier SPC on critical parameter", "Additional pre-dispatch inspection", "Packaging redesign", "COA verification step", "Operator retraining"]),
                                 owner="Supplier QA + IIL Procurement", due_date=str(due), closed_date=str(closed) if st.startswith("closed") else "",
                                 resolution_status=st, effectiveness_check="verified on next 3 lots" if st.startswith("closed") else ""))
                ncr[-1]["status"] = "closed" if st.startswith("closed") else "CAPA open"
            # supplier communication log
            ev = [(notif, "IIL -> supplier", "NCR notification", f"NCR {nn}: {qi[-1]['defect_narrative']}; {rj} {l['uom']} rejected; response requested within 7 days")]
            if ncr[-1]["supplier_acknowledged_date"]: ev.append((ack, "supplier -> IIL", "acknowledgement", "Receipt of NCR acknowledged; investigation started"))
            if resp: ev.append((resp, "supplier -> IIL", "response", resp_choice))
            if resp and capa and capa[-1]["ncr_id"] == nn:
                ev.append((min(resp + dt.timedelta(days=int(rng.integers(2, 8))), CUTOFF), "supplier -> IIL", "corrective action plan", capa[-1]["corrective_action"]))
                if capa[-1]["closed_date"]: ev.append((dt.date.fromisoformat(capa[-1]["closed_date"]), "IIL -> supplier", "closure", "Effectiveness verified; NCR closed"))
            elif not resp and (CUTOFF - notif).days > 14: ev.append((notif + dt.timedelta(days=10), "IIL -> supplier", "reminder / escalation", "No response received; escalated to supplier management"))
            for dte, direction, kind, txt in ev:
                if dte <= CUTOFF: comms.append(dict(communication_id=nid("COM"), ncr_id=nn, supplier_id=s, comm_date=str(dte), direction=direction, comm_type=kind, channel=random.choice(["email", "supplier portal", "call + email"]), narrative=txt))
    l["received_qty"] = round(sum(g["received_qty"] for g in l["_grns"]), 3)
    l["pending_qty"] = round(l["ordered_qty"] - l["received_qty"], 3)
    l["line_status"] = "closed" if l["pending_qty"] <= 1e-6 else ("open - partially received" if l["received_qty"] > 0 else "open - not received")

# ---------------- invoices / notes / payments ----------------
EXC = ["PRICE_MISMATCH", "QTY_BILLED_GT_ACCEPTED", "TAX_ERROR"]
for l in po_l:
    h = POH[l["po_id"]]; s = h["supplier_id"]; sp = S.loc[s]
    for g in l["_grns"]:
        shp = next(x for x in ship if x["shipment_id"] == g["shipment_id"]) if False else None
        idate = max(dt.date.fromisoformat(h["issue_date"]), dt.date.fromisoformat(g["grn_date"]) + dt.timedelta(days=int(rng.integers(0, 10)) - (5 if sp.origin == "INT" else 0)))
        if idate > CUTOFF: continue
        err = rng.random() < sp.invoice_error_prob
        billed_qty = g["received_qty"]; price = l["unit_price_doc"]; tax = GST
        exc = ""
        if g["rejected_qty"] > 0: exc = "QTY_BILLED_GT_ACCEPTED"   # supplier bills received incl. rejected
        if l["agreed_volume_discount_pct"] > 0 and rng.random() < 0.08 and not exc:
            price = l["list_price_doc"]; exc = "VOLUME_DISCOUNT_NOT_APPLIED"
        if err and not exc:
            e = random.choice(["PRICE_MISMATCH", "PRICE_MISMATCH", "TAX_ERROR"])
            if e == "PRICE_MISMATCH": price = price * rng.uniform(1.015, 1.06)
            if e == "TAX_ERROR": tax = 0.17
            exc = exc or e
        fxr = fxd(idate) if l["currency"] == "USD" else 1
        net = billed_qty * price
        iid = nid("INV")
        inv_h.append(dict(invoice_id=iid, supplier_invoice_no=f"{s}-{rng.integers(1e5, 9e5)}", supplier_id=s, po_id=l["po_id"], invoice_date=str(idate),
                          received_date=str(idate + dt.timedelta(days=int(rng.integers(0, 4)))), currency=l["currency"], fx_rate=fxr, payment_terms=h["payment_terms"]))
        ilid = nid("INVL")
        match = "MATCHED" if not exc else "EXCEPTION"
        inv_l.append(dict(invoice_line_id=ilid, invoice_id=iid, po_line_id=l["po_line_id"], grn_line_id=g["grn_line_id"], material_id=l["material_id"],
                          agreed_qty=g["accepted_qty"], billed_qty=billed_qty, realised_qty=g["accepted_qty"], unit_price_billed_doc=round(price, 6), unit_price_po_doc=l["unit_price_doc"],
                          net_amount_doc=round(net, 2), discount_available_pct=l["early_pay_discount_pct"], tax_pct=tax, tax_amount_doc=round(net * tax, 2),
                          gross_amount_doc=round(net * (1 + tax), 2), net_amount_PKR=round(net * fxr, 2), gross_amount_PKR=round(net * (1 + tax) * fxr, 2),
                          three_way_match=match, exception_code=exc, demand_source=l["demand_source"], bom_version=l["bom_version"]))
        # notes
        corr = 0.0
        if exc == "QTY_BILLED_GT_ACCEPTED":
            corr = g["rejected_qty"] * price * (1 + tax)
        elif exc in ("PRICE_MISMATCH", "VOLUME_DISCOUNT_NOT_APPLIED"):
            corr = billed_qty * (price - l["unit_price_doc"]) * (1 + tax)
        elif exc == "TAX_ERROR":
            corr = -billed_qty * price * (GST - tax)   # under-billed tax: supplier debit note to IIL (adds payable)
        resolve = idate + dt.timedelta(days=int(rng.integers(5, 40)))
        if exc and resolve <= CUTOFF and abs(corr) > 0:
            notes.append(dict(note_id=nid("CDN"), note_type="credit note" if corr > 0 else "debit note", invoice_line_id=ilid, ncr_id=next((n["ncr_id"] for n in ncr if n["grn_line_id"] == g["grn_line_id"]), ""),
                              supplier_id=s, note_date=str(resolve), reason=exc, amount_doc=round(abs(corr), 2), currency=l["currency"],
                              amount_PKR=round(abs(corr) * fxr, 2), sign=-1 if corr > 0 else 1))
        if exc:
            vq = billed_qty - g["accepted_qty"]
            twm.append(dict(exception_id=nid("TWM"), invoice_line_id=ilid, po_line_id=l["po_line_id"], grn_line_id=g["grn_line_id"], supplier_id=s, exception_code=exc,
                            po_price_doc=l["unit_price_doc"], invoice_price_doc=round(price, 6), accepted_qty=g["accepted_qty"], billed_qty=billed_qty, qty_variance=round(vq, 3),
                            price_variance_doc=round((price - l["unit_price_doc"]) * billed_qty, 2), tax_variance_doc=round(net * (tax - GST), 2),
                            total_variance_doc=round(abs(corr), 2), detected_date=inv_h[-1]["received_date"], resolution=("credit note" if corr > 0 else "debit note") if resolve <= CUTOFF else "pending supplier",
                            resolved_date=str(resolve) if resolve <= CUTOFF else "", status="resolved" if resolve <= CUTOFF else "open - invoice blocked"))
        payable = net * (1 + tax) - (corr if (exc and resolve <= CUTOFF) else 0)
        blocked = bool(exc) and not (resolve <= CUTOFF)
        inv_l[-1]["payable_amount_doc"] = round(payable, 2); inv_l[-1]["blocked_for_payment"] = "Y" if blocked else "N"
        td = terms_days(h["payment_terms"]); due = idate + dt.timedelta(days=td)
        inv_l[-1]["due_date"] = str(due)
        if blocked: continue
        start = max(due, resolve) if exc else due
        take_disc = l["early_pay_discount_pct"] > 0 and not exc and rng.random() < .55
        if take_disc: pdate = idate + dt.timedelta(days=int(rng.integers(5, 11))); amt = payable - net * l["early_pay_discount_pct"]
        else:
            late = rng.random() < .075
            pdate = start + dt.timedelta(days=int(rng.integers(5, 45)) if late else -int(rng.integers(0, 4))); amt = payable
        inv_l[-1]["discount_taken_doc"] = round(net * l["early_pay_discount_pct"], 2) if take_disc else 0.0
        splits = [1.0] if rng.random() > .07 else [.6, .4]
        for k, f in enumerate(splits):
            pd_ = max(idate, pdate) + dt.timedelta(days=k * int(rng.integers(10, 30)))
            if pd_ > CUTOFF: continue
            pyid = nid("PAY"); pfx = fxd(pd_) if l["currency"] == "USD" else 1
            pay.append(dict(payment_id=pyid, supplier_id=s, payment_date=str(pd_), method="LC retirement" if h["payment_terms"] == "LC at sight" else random.choice(["Bank transfer", "Cheque", "IBFT"]),
                            currency=l["currency"], amount_doc=round(amt * f, 2), fx_rate=pfx, amount_PKR=round(round(amt * f, 2) * pfx, 2)))
            alloc.append(dict(allocation_id=nid("ALC"), payment_id=pyid, invoice_line_id=ilid, allocated_doc=round(amt * f, 2), allocated_PKR=round(round(amt * f, 2) * pfx, 2),
                              partial_flag="Y" if len(splits) > 1 else "N", days_after_due=(pd_ - due).days, discount_taken_flag="Y" if take_disc else "N"))

# ---------------- write ----------------
def W(name, rows):
    df = rows if isinstance(rows, pd.DataFrame) else pd.DataFrame(rows)
    df = df[[c for c in df.columns if not c.startswith("_")]]
    df.to_csv(os.path.join(OUT, name + ".csv"), index=False); return df
T = {}
depts = pd.DataFrame([dict(record_type="department", site_id="PLT-HUB", department_id=d_, department_name=n_, role=r_) for d_, n_, r_ in [
    ("DEP-PP", "Production Planning", "raises BOM-driven PRs"), ("DEP-MNT", "Maintenance", "raises MRO/spares PRs"), ("DEP-PROC", "Procurement", "RFQ, contracts, POs"),
    ("DEP-QA", "Quality Assurance", "inspection, NCR, CAPA"), ("DEP-STR", "Stores", "GRN"), ("DEP-FIN", "Finance / AP", "invoice match, payment")]])
sites = dim_plant.rename(columns={"plant_id": "site_id", "plant_name": "site_name"}).assign(record_type="site")
T["company_sites_departments"] = W("company_sites_departments", pd.concat([sites, depts], ignore_index=True))
T["product_bom"] = W("product_bom", bomc)
mm2 = dim_material.assign(record_type="material", item_id=dim_material.material_id)
eq2 = dim_equipment.assign(record_type="machine", item_id=dim_equipment.equipment_id, name=dim_equipment.equipment_category, type="machine")
T["materials_machines"] = W("materials_machines", pd.concat([mm2, eq2], ignore_index=True))
T["equipment_material_links"] = W("equipment_material_links", links)
T["supplier_master"] = W("supplier_master", dim_supplier); T["fx_rates_daily"] = W("fx_rates_daily", dim_fx)
T["contracts_price_agreements"] = W("contracts_price_agreements", contracts)
T["pr_headers"] = W("pr_headers", pr_h); T["pr_lines"] = W("pr_lines", pr_l); T["pr_approvals"] = W("pr_approvals", pr_ap)
T["rfq_events"] = W("rfq_events", rfq_h); T["supplier_bids"] = W("supplier_bids", rfq_b); T["bid_evaluations"] = W("bid_evaluations", bid_ev); T["sourcing_awards"] = W("sourcing_awards", rfq_a)
T["po_headers"] = W("po_headers", po_h); T["po_lines"] = W("po_lines", po_l); T["po_approval_history"] = W("po_approval_history", po_ap)
T["shipments_asn"] = W("shipments_asn", ship); T["grn_headers"] = W("grn_headers", grn_h); T["grn_lines"] = W("grn_lines", grn)
T["quality_inspections"] = W("quality_inspections", qi); T["ncr_cases"] = W("ncr_cases", ncr); T["supplier_communications"] = W("supplier_communications", comms)
T["capa_corrective_actions"] = W("capa_corrective_actions", capa)
T["invoice_headers"] = W("invoice_headers", inv_h); T["invoice_lines"] = W("invoice_lines", inv_l); T["three_way_match_exceptions"] = W("three_way_match_exceptions", twm)
T["credit_debit_notes"] = W("credit_debit_notes", notes); T["payment_headers"] = W("payment_headers", pay); T["payment_allocations"] = W("payment_allocations", alloc)

# ---------------- fact_po_line (pre-aggregated children: no duplicate spend) ----------------
pl = T["po_lines"].drop(columns=["required_by_date"]).merge(T["po_headers"][["po_id", "supplier_id", "issue_date", "approved_date", "payment_terms"]], on="po_id") \
     .merge(T["pr_lines"][["pr_line_id", "pr_id", "pr_line_date", "pr_line_approval_date", "required_by_date"]], on="pr_line_id")
g = T["grn_lines"].groupby("po_line_id").agg(received_qty_g=("received_qty", "sum"), accepted_qty=("accepted_qty", "sum"), rejected_qty=("rejected_qty", "sum"),
                                            first_grn_date=("grn_date", "min"), last_grn_date=("grn_date", "max"), grn_count=("grn_line_id", "count"))
il = T["invoice_lines"].merge(T["invoice_headers"][["invoice_id", "invoice_date"]], on="invoice_id")
iv = il.groupby("po_line_id").agg(invoiced_qty=("billed_qty", "sum"), invoiced_net_PKR=("net_amount_PKR", "sum"), invoiced_gross_PKR=("gross_amount_PKR", "sum"), invoice_count=("invoice_line_id", "count"),
                                  exception_lines=("three_way_match", lambda x: (x == "EXCEPTION").sum()), discount_available_doc=("discount_available_pct", "max"),
                                  discount_taken_doc=("discount_taken_doc", "sum"), first_invoice_date=("invoice_date", "min"))
pa = T["payment_allocations"].merge(T["invoice_lines"][["invoice_line_id", "po_line_id"]], on="invoice_line_id") \
     .merge(T["payment_headers"][["payment_id", "payment_date"]], on="payment_id")
pv = pa.groupby("po_line_id").agg(paid_PKR=("allocated_PKR", "sum"), payment_count=("allocation_id", "count"), last_payment_date=("payment_date", "max"),
                                  max_days_after_due=("days_after_due", "max"))
fact = pl.merge(g, on="po_line_id", how="left").merge(iv, on="po_line_id", how="left").merge(pv, on="po_line_id", how="left")
for c in ["invoiced_qty", "received_qty_g", "accepted_qty", "rejected_qty", "grn_count", "invoiced_net_PKR", "invoiced_gross_PKR", "invoice_count", "exception_lines", "discount_taken_doc", "paid_PKR", "payment_count"]:
    fact[c] = fact[c].fillna(0)
d = lambda c: pd.to_datetime(fact[c])
fact["pr_to_po_days"] = (d("issue_date") - d("pr_line_date")).dt.days
fact["po_to_grn_days"] = (d("first_grn_date") - d("issue_date")).dt.days
fact["grn_to_pay_days"] = (d("last_payment_date") - d("first_grn_date")).dt.days
fact["delivery_delay_days"] = (d("last_grn_date") - d("promised_date")).dt.days
fact["on_time_flag"] = np.where(fact.first_grn_date.isna(), "", np.where(fact.delivery_delay_days <= 0, "Y", "N"))
fact["in_full_flag"] = np.where(fact.accepted_qty + 1e-6 >= fact.ordered_qty, "Y", "N")
fact["otif_flag"] = np.where((fact.on_time_flag == "Y") & (fact.in_full_flag == "Y"), "Y", "N")
gross_inv_open = fact.invoiced_gross_PKR - fact.paid_PKR
fact["open_payable_PKR"] = gross_inv_open.round(2)
fact["month"] = pd.to_datetime(fact.issue_date).dt.to_period("M").astype(str)
fact["origin"] = fact.supplier_id.map(S.origin)
fact["material_type"] = fact.material_id.map(M.type)
fact["committed_spend_PKR"] = fact.line_value_PKR
fact["lead_time_variance_days"] = fact.po_to_grn_days - fact.promised_lead_days
fact["realised_unit_price_PKR"] = np.where(fact.invoiced_qty > 0, fact.invoiced_net_PKR / fact.invoiced_qty.replace(0, np.nan), np.nan)
fact["negotiated_savings_PKR"] = ((fact.baseline_price_PKR - fact.negotiated_price_PKR) * fact.ordered_qty).round(2)
fact["realised_savings_PKR"] = ((fact.baseline_price_PKR - fact.realised_unit_price_PKR) * fact.invoiced_qty).round(2)
fact["savings_leakage_PKR"] = ((fact.realised_unit_price_PKR - fact.negotiated_price_PKR) * fact.invoiced_qty).round(2)
fact["required_by_met_flag"] = np.where(fact.first_grn_date.isna(), "", np.where(pd.to_datetime(fact.last_grn_date) <= pd.to_datetime(fact.required_by_date), "Y", "N"))
fact = fact.drop(columns=["received_qty_g"])
T["p2p_po_line_fact"] = W("p2p_po_line_fact", fact)
print({k: len(v) for k, v in T.items()})
