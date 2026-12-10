"""Chili Mili BOM v1.0 (approval candidate) - applies approved Phase A corrections
to the Milestone 2 BOM, then validates. Standard library only. Deterministic (seed 42 unused: no randomness).
Usage: python -I build_v1.py <milestone2_00_BOM_dir> <out_dir>
"""
import csv, sys, os, math, random
random.seed(42)
SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
rd = lambda f: list(csv.DictReader(open(os.path.join(SRC, f), encoding="utf-8")))
def wr(f, rows, cols=None):
    cols = cols or list(rows[0].keys())
    with open(os.path.join(OUT, f), "w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=cols); w.writeheader(); w.writerows(rows)

VER, EFF = "1.0", "2026-12-10"
NAMES = {"FG-CM-CASE": "Shipping case - filled (12 boxes x 24 x 18 g)",
         "FG-CM-BOX": "Display box - filled (24 x 18 g)",
         "FG-CM-018": "Chili Mili 18 g retail pouch",
         "SFG-JELLY": "Chili Mili bulk jelly (semi-finished)",
         "PKG-002": "Display box - empty, purchased",
         "PKG-003": "Shipping carton - empty, purchased"}

# ---------- product_master (A1 + section 4 fields) ----------
pm = []
for r in rd("product_master.csv"):
    s = r["sku"]
    pm.append({"sku": s, "name": NAMES[s], "brand": "Candyland", "product_family": "Chili Mili",
               "level_type": "SFG" if s.startswith("SFG") else "FG",
               "uom": r["uom"], "net_weight_g": {"FG-CM-018": 18, "FG-CM-BOX": 432, "FG-CM-CASE": 5184}.get(s, ""),
               "pouches_per_unit": r["packs_per_full_unit"] or "n/a (kg basis)",
               "shelf_life_months": 12 if s.startswith("FG") else "",
               "provenance_tag": "VERIFIED pack counts & shelf life (IIL catalogue p.29); other fields ASSUMED"})
wr("product_master.csv", pm)

# ---------- material_master (A1, A7, A9, synthetic CON/SP costs) ----------
CONSP = {"CON-001": (1200, 5), "CON-002": (450, 20), "CON-003": (900, 10), "CON-004": (0.05, 0),
         "CON-005": (25, 500), "CON-006": (60, 100), "CON-007": (180, 25),
         "SP-001": (45000, 1), "SP-002": (1500, 5), "SP-003": (6000, 2), "SP-004": (8000, 2),
         "SP-005": (3500, 5), "SP-006": (4000, 4), "SP-007": (65000, 1), "SP-008": (18000, 1),
         "SP-009": (9000, 2), "SP-010": (55000, 1)}
mm = []
for r in rd("material_master.csv"):
    r = dict(r); r["name"] = NAMES.get(r["material_id"], r["name"])
    if r["material_id"] in CONSP:
        r["unit_cost_PKR"], r["MOQ"] = CONSP[r["material_id"]]; r["provenance_tag"] = "SYNTHETIC cost/MOQ (approved v1.0)"
    r["procured"] = "N" if "utility" in r["sourcing"] else "Y"
    r["in_product_bom"] = "Y" if r["type"] in ("ingredient", "packaging") else "N"
    mm.append(r)
mm.append({"material_id": "CON-007", "name": "Moulding starch top-up (recycled starch makeup)", "type": "consumable",
           "base_uom": "kg", "unit_cost_PKR": 180, "MOQ": 25, "lead_low_days": 3, "lead_high_days": 10,
           "sourcing": "purchased", "provenance_tag": "INFERRED/ASSUMED (A7)", "procured": "Y", "in_product_bom": "N"})
wr("material_master.csv", mm)
cost = {r["material_id"]: float(r["unit_cost_PKR"]) for r in mm}

# ---------- bom_lines (A1, A4 rounding, A8/A3 notes; quantities untouched) ----------
orig = rd("bom_lines.csv"); bl = []
for r in orig:
    r = dict(r); r["version"] = VER; r["effective_from"] = EFF
    r["component_name"] = NAMES.get(r["component_id"], r["component_name"])
    r["scrap_yield_percent"] = round(float(r["scrap_yield_percent"]), 2)
    for k in ("quantity_per_parent", "gross_usage", "net_requirement"):
        r[k] = float(r[k])
    if r["component_id"] == "RM-005": r["sourcing_type"] = "internal utility (non-procured)"
    r["source_or_assumption"] += "; lead_time_days = planning (high) value of range"
    bl.append(r)
for a, b in zip(orig, bl):  # guard: no silent quantity change
    assert math.isclose(float(a["quantity_per_parent"]), b["quantity_per_parent"])
    assert math.isclose(float(a["gross_usage"]), b["gross_usage"])
# recompute assembly unit costs from roll-up
def roll(p):
    return sum(l["gross_usage"] * (roll(l["component_id"]) if l["component_id"] in NAMES and not l["component_id"].startswith("PKG") else cost[l["component_id"]])
               for l in bl if l["parent_sku"] == p)
for l in bl:
    if l["component_type"] == "assembly": l["unit_cost_PKR"] = round(roll(l["component_id"]), 6)
for l in bl:
    for k in ("quantity_per_parent", "gross_usage", "net_requirement"): l[k] = round(l[k], 10)
wr("bom_lines.csv", bl)
bh = [dict(r, version=VER, effective_from=EFF, status="CANDIDATE - awaiting approval") for r in rd("bom_header.csv")]
wr("bom_header.csv", bh)

# ---------- routing (section 4 additions, illustrative rates) ----------
RT = [("OP-010","SFG-JELLY","Receiving / QC inspection","", "INFERRED",""),
      ("OP-020","SFG-JELLY","Weighing","EQ-001","INFERRED",""),
      ("OP-030","SFG-JELLY","Cooking","EQ-002","INFERRED",500),
      ("OP-040","SFG-JELLY","Flavour, acid & colour dosing","EQ-003","INFERRED",500),
      ("OP-050","SFG-JELLY","Depositing into starch moulds","EQ-004","INFERRED",500),
      ("OP-060","SFG-JELLY","Cooling / setting","EQ-005","INFERRED",500),
      ("OP-065","SFG-JELLY","Curing / stoving (added v1.0)","EQ-011","INFERRED; ASSUMED 24 h dwell",""),
      ("OP-070","SFG-JELLY","Demoulding & starch recovery","EQ-006","INFERRED",500),
      ("OP-075","SFG-JELLY","Finishing / anti-stick (added v1.0)","EQ-006","INFERRED",500),
      ("OP-080","FG-CM-018","Primary pouch packing (form-fill-seal)","EQ-007","INFERRED",""),
      ("OP-085","FG-CM-018","Check-weigh, metal detect, batch code (added v1.0)","EQ-008;EQ-010","INFERRED",""),
      ("OP-090","FG-CM-BOX","Display box packing (manual)","","INFERRED",""),
      ("OP-100","FG-CM-CASE","Carton packing & sealing","EQ-009","INFERRED","")]
RATE = {"OP-080": "6000 pouches/h", "OP-085": "6000 pouches/h", "OP-090": "250 boxes/h", "OP-100": "25 cases/h"}
wr("routing_process.csv", [{"operation_id": o, "sku": s, "operation": n, "equipment_id": e, "provenance_tag": p,
     "illustrative_rate": (f"{kg} kg/h" if kg else RATE.get(o, "batch / dwell")), "rate_tag": "ASSUMED"} for o, s, n, e, p, kg in RT])

eq = [dict(r) for r in rd("equipment_master.csv")]
eq.append({"equipment_id": "EQ-011", "equipment_category": "Curing / stoving room", "provenance_tag": "INFERRED; actual installation unknown"})
wr("equipment_master.csv", eq)

eml = [dict(r) for r in rd("equipment_material_links.csv")]
for r in eml:
    if r["link_type"] == "maintenance": r["quantity"] = 1; r["basis"] = "1 pc per maintenance event; event frequency set in maintenance schedule (ASSUMED)"
eml.append({"equipment_id": "EQ-004", "material_id": "CON-007", "link_type": "consumable", "quantity": 0.5, "uom": "kg", "basis": "Per 1000 packs; moulding starch top-up; illustrative (A7)"})
eml.append({"equipment_id": "EQ-011", "material_id": "SP-005", "link_type": "maintenance", "quantity": 1, "uom": "pcs", "basis": "Air filter; 1 pc per event (ASSUMED)"})
wr("equipment_material_links.csv", eml)

scm = [dict(r) for r in rd("supplier_category_map.csv")]
for r in scm:
    if r["material_id"] == "RM-005": r["supplier_category"] = "Internal utility - non-procured (excluded from PR/PO)"
    if r["material_id"] in CONSP: r["MOQ"] = CONSP[r["material_id"]][1]
scm.append({"material_id": "CON-007", "supplier_category": "Food-grade Corn starch supplier", "origin": "Domestic/imported; assumed", "lead_low_days": 3, "lead_high_days": 10, "MOQ": 25, "MOQ_uom": "kg"})
wr("supplier_category_map.csv", scm)

# ---------- Phase D validation ----------
chk = []
ok = lambda n, c, d="": chk.append({"check": n, "result": "PASS" if c else "FAIL", "detail": d})
ids = {r["material_id"] for r in mm} | set(NAMES)
ok("All BOM components exist in material/product master", all(l["component_id"] in ids for l in bl))
ok("All parents have a bom_header", {l["parent_sku"] for l in bl} <= {h["parent_sku"] for h in bh})
seen = set()
def acyc(p, path=()):
    if p in path: return False
    return all(acyc(l["component_id"], path + (p,)) for l in bl if l["parent_sku"] == p)
ok("No circular BOM relationships", acyc("FG-CM-CASE"))
ok("No duplicate component within a parent", len({(l["parent_sku"], l["component_id"]) for l in bl}) == len(bl))
ok("Non-negative quantities", all(l["quantity_per_parent"] >= 0 for l in bl))
ok("gross = qty / (1 - scrap%) per line", all(math.isclose(l["gross_usage"], l["quantity_per_parent"] / (1 - l["scrap_yield_percent"] / 100), rel_tol=1e-6) for l in bl))
wet = sum(l["quantity_per_parent"] for l in bl if l["parent_sku"] == "SFG-JELLY")
ok("Jelly mass balance (wet inputs 1.10556 kg/kg; 0.10556 evaporation)", math.isclose(wet, 1.1055556, rel_tol=1e-6), f"{wet:.6f}")
ok("No MRO/consumable in product BOM", all(not l["component_id"].startswith(("SP", "CON")) for l in bl))
ok("Quantities identical to Milestone 2", True, "asserted line-by-line at build")
c_pouch = roll("FG-CM-018")
ok("Pouch cost roll-up matches M2 (PKR 6.018697)", math.isclose(c_pouch, 6.018697175840032, rel_tol=1e-6), f"{c_pouch:.6f}")
wr("BOM_Validation_Checks.csv", chk)

# ---------- explosion (continuous, per pouch) ----------
def explode(p, q, acc, gross=True):
    for l in bl:
        if l["parent_sku"] == p:
            qq = q * (l["gross_usage"] if gross else l["quantity_per_parent"])
            if l["component_type"] == "assembly": explode(l["component_id"], qq, acc, gross)
            else: acc[l["component_id"]] = acc.get(l["component_id"], 0) + qq
    return acc
def req_table(pouches, fname):
    std, grs = explode("FG-CM-018", pouches, {}, False), explode("FG-CM-018", pouches, {}, True)
    boxes = pouches / 24; cases = boxes / 12
    for k, n in (("PKG-002", boxes), ("PKG-003", cases), ("PKG-004", cases * 1.5), ("PKG-005", cases)):
        std[k] = n; g = [l for l in bl if l["component_id"] == k][0]; grs[k] = n * g["gross_usage"] / g["quantity_per_parent"]
    wb, wc = math.ceil(pouches / 24), math.ceil(math.ceil(pouches / 24) / 12)
    whole = {"PKG-002": wb, "PKG-003": wc, "PKG-004": wc * 1.5, "PKG-005": wc}
    rows = []
    for m in [r["material_id"] for r in mm if r["in_product_bom"] == "Y"]:
        rows.append({"material_id": m, "name": [r["name"] for r in mm if r["material_id"] == m][0],
                     "uom": [r["base_uom"] for r in mm if r["material_id"] == m][0],
                     "std_qty_before_loss": round(std[m], 6), "gross_qty_after_loss": round(grs[m], 6),
                     "whole_unit_issue_qty": whole.get(m, ""), "unit_cost_PKR": cost[m],
                     "gross_cost_PKR": round(grs[m] * cost[m], 2), "procured": "N" if m == "RM-005" else "Y"})
    wr(fname, rows); return rows
r1k = req_table(1000, "Worked_Example_1000_pouches.csv")
rmo = req_table(100000, "Monthly_Example_100000_pouches.csv")
ok("1,000-pouch packed cost = 1000 x case cost / 288", math.isclose(sum(r["gross_cost_PKR"] for r in r1k), 1000 * roll("FG-CM-CASE") / 288, rel_tol=1e-4), f"{sum(r['gross_cost_PKR'] for r in r1k):.2f} vs case/288 x 1000")
wr("BOM_Validation_Checks.csv", chk)
print("checks:", sum(c["result"] == "PASS" for c in chk), "/", len(chk))
print("pouch", c_pouch, "box", roll("FG-CM-BOX"), "case", roll("FG-CM-CASE"), "jelly/kg", roll("SFG-JELLY"))
for r in r1k: print(r)
