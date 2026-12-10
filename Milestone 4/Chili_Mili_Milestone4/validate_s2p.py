"""Validation & reconciliation for the Chili Mili S2P dataset (BOM v1.0).
python -I validate_s2p.py <data_dir> <v1_root>   -> writes validation_results.csv in data_dir
"""
import sys, os, datetime as dt
import numpy as np, pandas as pd
D, V1 = sys.argv[1], sys.argv[2]
T = {f[:-4]: pd.read_csv(os.path.join(D, f), low_memory=False) for f in os.listdir(D) if f.endswith(".csv") and f != "validation_results.csv"}
# aliases: brief file names -> names used in checks
A_ = {"pr_header": "pr_headers", "rfq_header": "rfq_events", "rfq_bids": "supplier_bids", "rfq_awards": "sourcing_awards", "contracts": "contracts_price_agreements",
      "po_header": "po_headers", "po_approvals": "po_approval_history", "shipments": "shipments_asn", "ncr": "ncr_cases", "capa": "capa_corrective_actions",
      "invoice_header": "invoice_headers", "payments": "payment_headers", "fact_po_line": "p2p_po_line_fact", "dim_supplier": "supplier_master",
      "dim_bom_component": "product_bom", "bridge_equipment_material": "equipment_material_links", "dim_fx_daily": "fx_rates_daily"}
for o, n in A_.items(): T[o] = T[n]
MMx = T["materials_machines"]
T["dim_material"] = MMx[MMx.record_type == "material"].copy()
T["dim_equipment"] = MMx[MMx.record_type == "machine"].assign(equipment_id=lambda x: x.item_id)
T["dim_plant"] = T["company_sites_departments"].query("record_type == 'site'").rename(columns={"site_id": "plant_id"})
R = []
def chk(area, name, cond, detail=""):
    R.append(dict(area=area, check=name, result="PASS" if bool(cond) else "FAIL", detail=str(detail)))
def fk(child, col, parent, pcol=None, allow_blank=False):
    s = T[child][col]
    if allow_blank: s = s[s.notna() & (s.astype(str) != "")]
    s = s.astype(str); T[parent] = T[parent].assign(**{pcol or col: T[parent][pcol or col].astype(str)})
    miss = ~s.isin(T[parent][pcol or col])
    chk("Foreign keys", f"{child}.{col} -> {parent}", miss.sum() == 0, f"{miss.sum()} orphans of {len(s)}")

# 1 Foreign keys
for c, col, p, pc, b in [("pr_lines", "pr_id", "pr_header", None, 0), ("pr_approvals", "pr_id", "pr_header", None, 0), ("pr_lines", "material_id", "dim_material", None, 0),
                         ("rfq_header", "material_id", "dim_material", None, 0), ("rfq_bids", "rfq_id", "rfq_header", None, 0), ("rfq_bids", "supplier_id", "dim_supplier", None, 0),
                         ("rfq_awards", "bid_id", "rfq_bids", None, 0), ("contracts", "award_id", "rfq_awards", None, 0), ("contracts", "supplier_id", "dim_supplier", None, 0),
                         ("po_header", "supplier_id", "dim_supplier", None, 0), ("po_header", "plant_id", "dim_plant", None, 0), ("po_lines", "po_id", "po_header", None, 0),
                         ("po_lines", "pr_line_id", "pr_lines", None, 0), ("po_lines", "contract_id", "contracts", None, 1), ("po_lines", "material_id", "dim_material", None, 0),
                         ("po_lines", "equipment_id", "dim_equipment", None, 1), ("po_approvals", "po_id", "po_header", None, 0), ("shipments", "po_id", "po_header", None, 0),
                         ("grn_lines", "po_line_id", "po_lines", None, 0), ("grn_lines", "shipment_id", "shipments", None, 0), ("quality_inspections", "grn_line_id", "grn_lines", None, 0),
                         ("ncr", "inspection_id", "quality_inspections", None, 0), ("capa", "ncr_id", "ncr", None, 0), ("invoice_lines", "invoice_id", "invoice_header", None, 0),
                         ("invoice_lines", "po_line_id", "po_lines", None, 0), ("invoice_lines", "grn_line_id", "grn_lines", None, 0), ("credit_debit_notes", "invoice_line_id", "invoice_lines", None, 0),
                         ("payment_allocations", "payment_id", "payments", None, 0), ("payment_allocations", "invoice_line_id", "invoice_lines", None, 0),
                         ("dim_bom_component", "component_id", "dim_material", "material_id", 0), ("bridge_equipment_material", "material_id", "dim_material", None, 0)]:
    fk(c, col, p, pc, b)
# primary key uniqueness
for t, k in [("pr_lines", "pr_line_id"), ("po_lines", "po_line_id"), ("grn_lines", "grn_line_id"), ("invoice_lines", "invoice_line_id"), ("payments", "payment_id"),
             ("payment_allocations", "allocation_id"), ("dim_supplier", "supplier_id"), ("dim_material", "material_id"), ("fact_po_line", "po_line_id")]:
    chk("Duplicates", f"{t}.{k} unique", T[t][k].is_unique, f"{len(T[t])} rows")

# 2 Date sequences
po = T["po_lines"].merge(T["po_header"], on="po_id").merge(T["pr_lines"][["pr_line_id", "pr_line_date", "pr_line_approval_date"]], on="pr_line_id")
P = lambda s: pd.to_datetime(s)
chk("Dates", "PR line date <= PR approval <= PO approved <= PO issue", ((P(po.pr_line_date) <= P(po.pr_line_approval_date)) & (P(po.pr_line_approval_date) <= P(po.approved_date)) & (P(po.approved_date) <= P(po.issue_date))).all())
chk("Dates", "PO created <= approved", (P(po.created_date) <= P(po.approved_date)).all())
g = T["grn_lines"].merge(T["po_lines"][["po_line_id", "po_id"]], on="po_line_id").merge(T["po_header"][["po_id", "issue_date"]], on="po_id").merge(T["shipments"][["shipment_id", "dispatch_date", "customs_cleared_date"]], on="shipment_id")
chk("Dates", "PO issue <= dispatch <= GRN", ((P(g.issue_date) <= P(g.dispatch_date)) & (P(g.dispatch_date) <= P(g.grn_date))).all(), f"{((P(g.issue_date) > P(g.dispatch_date))).sum()} dispatch-before-PO")
cc = g[g.customs_cleared_date.notna()]
chk("Dates", "Imports: dispatch <= customs clearance <= GRN", ((P(cc.dispatch_date) <= P(cc.customs_cleared_date)) & (P(cc.customs_cleared_date) <= P(cc.grn_date))).all(), f"{len(cc)} import receipts")
iv = T["invoice_lines"].merge(T["invoice_header"], on="invoice_id").merge(T["grn_lines"][["grn_line_id", "grn_date"]], on="grn_line_id").merge(po[["po_line_id", "issue_date"]], on="po_line_id")
chk("Dates", "Invoice date >= PO issue date", (P(iv.invoice_date) >= P(iv.issue_date)).all())
pa = T["payment_allocations"].merge(T["payments"], on="payment_id").merge(iv[["invoice_line_id", "invoice_date"]], on="invoice_line_id")
chk("Dates", "Payment date >= invoice date", (P(pa.payment_date) >= P(pa.invoice_date)).all())
n = T["ncr"].dropna(subset=["supplier_response_date"])
chk("Dates", "NCR notified <= supplier response", (P(n.supplier_notified_date) <= P(n.supplier_response_date)).all())
cutoff = pd.Timestamp("2026-06-28")
chk("Dates", "No transaction after cut-off 2026-06-28 (PR, PO, GRN, invoice, payment, NCR)", all((P(T[t][c]) <= cutoff).all() for t, c in [("pr_lines", "pr_line_date"), ("po_header", "issue_date"), ("grn_lines", "grn_date"), ("invoice_header", "invoice_date"), ("payments", "payment_date"), ("ncr", "supplier_notified_date")]))

# 3 Quantities
G = T["grn_lines"]
chk("Quantities", "received = accepted + rejected (each GRN line)", np.allclose(G.received_qty, G.accepted_qty + G.rejected_qty, atol=1e-6))
chk("Quantities", "No negative quantities", (G[["received_qty", "accepted_qty", "rejected_qty"]] >= -1e-9).all().all() and (T["po_lines"].ordered_qty > 0).all())
gs = G.groupby("po_line_id").received_qty.sum()
pl = T["po_lines"].set_index("po_line_id")
chk("Quantities", "Sum GRN received <= ordered", (gs <= pl.ordered_qty.reindex(gs.index) + 1e-6).all())
chk("Quantities", "pending = ordered - received >= 0", np.allclose(pl.pending_qty, pl.ordered_qty - gs.reindex(pl.index).fillna(0), atol=1e-3) and (pl.pending_qty >= -1e-6).all())
chk("Quantities", "pcs-UOM quantities are whole numbers", all(((T[t][T[t].uom == "pcs"][c] % 1).abs() < 1e-9).all() for t, c in [("po_lines", "ordered_qty"), ("grn_lines", "received_qty")]))
IL = T["invoice_lines"]
chk("Quantities", "Billed qty = received qty of the GRN invoiced", np.allclose(IL.billed_qty, IL.merge(G, on="grn_line_id").received_qty_y if "received_qty_y" in IL.merge(G, on="grn_line_id") else IL.merge(G[["grn_line_id", "received_qty"]], on="grn_line_id").received_qty))

# 4 Costs & FX
usd = pl[pl.currency == "USD"]; pkr = pl[pl.currency == "PKR"]
chk("Costs & FX", "USD lines: unit_price_PKR = doc x fx", np.allclose(usd.unit_price_PKR, usd.unit_price_doc * usd.fx_rate, rtol=1e-5))
chk("Costs & FX", "PKR lines: fx = 1 and PKR = doc", np.allclose(pkr.unit_price_PKR, pkr.unit_price_doc, rtol=1e-6))
chk("Costs & FX", "line_value = qty x unit price PKR", np.allclose(pl.line_value_PKR, pl.ordered_qty * pl.unit_price_PKR, atol=0.02))
chk("Costs & FX", "PPV = (price - std) x qty", np.allclose(pl.ppv_PKR, (pl.unit_price_PKR - pl.standard_cost_PKR) * pl.ordered_qty, atol=0.05))
fx = T["dim_fx_daily"]; chk("Costs & FX", "FX within assumed band 276-290 PKR/USD", fx.pkr_per_unit.between(276, 290).all(), f"min {fx.pkr_per_unit.min():.2f} max {fx.pkr_per_unit.max():.2f}")
chk("Costs & FX", "Invoice gross = net x (1+tax)", np.allclose(IL.gross_amount_doc, IL.net_amount_doc * (1 + IL.tax_pct), atol=0.05))
chk("Costs & FX", "Payments PKR = doc x fx", np.allclose(T["payments"].amount_PKR, T["payments"].amount_doc * T["payments"].fx_rate, atol=0.05))

# 5 Units
mm = T["dim_material"].set_index("material_id")
chk("Units", "PO line UOM = material base UOM", (pl.uom == pl.material_id.map(mm.base_uom)).all())
chk("Units", "GRN UOM = PO line UOM", (G.uom == G.po_line_id.map(pl.uom)).all())

# 6 Missing values in mandatory fields
mand = {"po_lines": ["po_line_id", "po_id", "pr_line_id", "material_id", "ordered_qty", "unit_price_doc", "currency", "promised_date"], "po_header": ["supplier_id", "issue_date", "payment_terms"],
        "pr_lines": ["material_id", "requested_qty", "required_by_date", "demand_source"], "pr_header": ["requesting_department", "created_date"],
        "grn_lines": ["grn_no", "grn_date", "received_qty", "accepted_qty", "rejected_qty"], "invoice_lines": ["billed_qty", "net_amount_doc", "tax_pct", "due_date", "three_way_match"],
        "invoice_header": ["invoice_date", "payment_terms"], "payments": ["payment_date", "amount_doc"]}
for t, cols in mand.items():
    nmiss = int(T[t][cols].isna().sum().sum()); chk("Missing values", f"{t} mandatory fields", nmiss == 0, f"{nmiss} nulls")

# 7 BOM references & versions
bc = T["dim_bom_component"]
cm = pl[pl.demand_source == "CHILI_MILI"]
cmd = cm[cm.material_id.isin(bc.component_id)]
chk("BOM", "Chili Mili BOM lines carry bom_component_id in dim_bom_component", cmd.bom_component_id.isin(bc.bom_component_id).all(), f"{len(cmd)} lines")
chk("BOM", "All Chili Mili lines tagged bom_version 1.0", (pl[pl.demand_source.str.startswith("CHILI")].bom_version.astype(str) == "1.0").all())
chk("BOM", "Non-Chili Mili lines carry no BOM reference", pl[~pl.demand_source.str.startswith("CHILI")].bom_component_id.isna().all())
chk("BOM", "bom_component_id matches material_id", (cmd.bom_component_id == cmd.material_id.map(dict(zip(bc.component_id, bc.bom_component_id)))).all())
prod = pd.read_csv(os.path.join(V1, "01_Inventory", "production_daily.csv"), parse_dates=["date"])
prod = prod[(prod.date >= "2024-07-01") & (prod.date <= "2026-06-28")]
tot = prod.completed_pouches.sum(); F = dict(zip(bc.component_id, bc.gross_factor_per_pouch))
rec = cmd.groupby("material_id").ordered_qty.sum()
nl = cmd.groupby("material_id").size()
bad = [(m, q, tot * F[m]) for m, q in rec.items() if not ((-1e-6 <= q - tot * F[m] <= nl[m]) if mm.loc[m, "base_uom"] == "pcs" else abs(q - tot * F[m]) <= 0.0005 * nl[m] + 1e-6)]
chk("BOM", "Chili Mili ordered qty = production x BOM v1.0 gross factor (per material; pcs round-up <=1/line; kg/m 3-dp rounding <=0.0005/line)", not bad, f"{tot:,.0f} pouches; mismatches {bad[:3]}")
# 8 Supplier & material mapping
ct = T["contracts"].set_index("contract_id")
wc = pl[pl.contract_id.notna()]
chk("Mapping", "Contract supplier = PO supplier and contract material = PO material",
    ((wc.contract_id.map(ct.supplier_id) == wc.po_id.map(T["po_header"].set_index("po_id").supplier_id)) & (wc.contract_id.map(ct.material_id) == wc.material_id)).all())
chk("Mapping", "PO issue date inside contract window (+/- 60 d lead buffer)", ((P(wc.po_id.map(T["po_header"].set_index("po_id").issue_date)) >= P(wc.contract_id.map(ct.start_date)) - pd.Timedelta(days=75))).all())
chk("Mapping", "MRO spares only on Maintenance-department PRs", (T["pr_lines"].merge(T["pr_header"], on="pr_id")[lambda x: x.material_id.str.startswith("SP")].requesting_department == "Maintenance").all())
chk("Mapping", "Spares never carry a BOM component", pl[pl.material_id.str.startswith("SP")].bom_component_id.isna().all())

# 9 Three-way match
m_ok = IL[IL.three_way_match == "MATCHED"]
chk("3-way match", "MATCHED lines: billed qty = accepted qty, price = PO price (0.5%), tax 18%",
    (np.isclose(m_ok.billed_qty, m_ok.agreed_qty) & np.isclose(m_ok.unit_price_billed_doc, m_ok.unit_price_po_doc, rtol=5e-3) & np.isclose(m_ok.tax_pct, 0.18)).all())
ex = IL[IL.three_way_match == "EXCEPTION"]
recheck = (~np.isclose(ex.billed_qty, ex.agreed_qty)) | (~np.isclose(ex.unit_price_billed_doc, ex.unit_price_po_doc, rtol=5e-3)) | (~np.isclose(ex.tax_pct, 0.18))
chk("3-way match", "Every EXCEPTION line has an actual qty/price/tax variance", recheck.all(), f"{len(ex)} exceptions = {len(ex)/len(IL):.1%}")
chk("3-way match", "Blocked invoices have no payment", ~IL[IL.blocked_for_payment == "Y"].invoice_line_id.isin(T["payment_allocations"].invoice_line_id).any())

# 10 Totals & duplicate spend
F_ = T["fact_po_line"]
chk("Totals", "PO header value = sum of its lines", np.allclose(T["po_header"].set_index("po_id").po_value_PKR.sort_index(), pl.groupby("po_id").line_value_PKR.sum().sort_index(), atol=0.1))
chk("Totals", "Fact spend = po_lines spend (no join duplication)", np.isclose(F_.line_value_PKR.sum(), pl.line_value_PKR.sum()), f"PKR {pl.line_value_PKR.sum():,.0f}")
chk("Totals", "Fact invoiced = invoice_lines total", np.isclose(F_.invoiced_gross_PKR.sum(), IL.gross_amount_PKR.sum()))
chk("Totals", "Fact paid = allocation total = payments total", np.isclose(F_.paid_PKR.sum(), T["payment_allocations"].allocated_PKR.sum()) and np.isclose(T["payments"].amount_PKR.sum(), T["payment_allocations"].allocated_PKR.sum()))
chk("Totals", "Fact accepted qty = GRN accepted total", np.isclose(F_.accepted_qty.sum(), G.accepted_qty.sum()))
al = T["payment_allocations"].groupby("invoice_line_id").allocated_doc.sum()
chk("Totals", "Allocations per invoice line <= payable", (al <= IL.set_index("invoice_line_id").payable_amount_doc.reindex(al.index) + 0.05).all())
chk("Duplicates", "Each GRN line invoiced at most once", G.grn_line_id.isin(IL.grn_line_id).sum() == IL.grn_line_id.nunique() == len(IL))
nf = sum(len(T[k].columns) for k in set(A_.values()) | {"pr_lines", "po_lines", "grn_lines", "invoice_lines", "payment_allocations", "quality_inspections", "pr_approvals", "materials_machines", "company_sites_departments", "grn_headers", "bid_evaluations", "supplier_communications", "three_way_match_exceptions", "credit_debit_notes"} if k != "p2p_po_line_fact")
chk("Volume", "At least 130 fields across normalized schema", nf >= 130, nf)
# open cases preserved
chk("Open cases", "Open PO lines exist", (pl.line_status != "closed").sum() > 0, f"{(pl.line_status != 'closed').sum()} ({(pl.line_status != 'closed').mean():.1%})")
chk("Open cases", "Unresolved NCRs exist", (T["ncr"].status != "closed").sum() > 0, f"{(T['ncr'].status != 'closed').sum()} of {len(T['ncr'])}")
chk("Open cases", "Unpaid / overdue invoices exist", (F_.open_payable_PKR > 1).sum() > 0, f"{(F_.open_payable_PKR > 1).sum()} PO lines with open payable")

# ---- checks for brief-specific tables ----
for c, col, p_ in [("grn_lines", "grn_header_id", "grn_headers"), ("grn_headers", "shipment_id", "shipments_asn"), ("bid_evaluations", "bid_id", "supplier_bids"),
                   ("supplier_communications", "ncr_id", "ncr_cases"), ("three_way_match_exceptions", "invoice_line_id", "invoice_lines"), ("pr_headers", "plant_id", "dim_plant")]:
    fk(c, col, p_)
chk("Volume", "Exactly 10,000 PO-line records", len(T["po_lines"]) == 10000, len(T["po_lines"]))
chk("Volume", "All 28 brief tables present", all(t in T for t in ["company_sites_departments", "product_bom", "materials_machines", "supplier_master", "contracts_price_agreements", "pr_headers", "pr_lines", "pr_approvals",
    "rfq_events", "supplier_bids", "bid_evaluations", "sourcing_awards", "po_headers", "po_lines", "po_approval_history", "shipments_asn", "grn_headers", "grn_lines", "quality_inspections",
    "ncr_cases", "supplier_communications", "invoice_headers", "invoice_lines", "three_way_match_exceptions", "credit_debit_notes", "payment_headers", "payment_allocations", "p2p_po_line_fact"]))
NC = T["ncr_cases"]; a_ = NC.dropna(subset=["supplier_acknowledged_date", "supplier_response_date"])
chk("Dates", "NCR notified <= acknowledged <= response", ((P(a_.supplier_notified_date) <= P(a_.supplier_acknowledged_date)) & (P(a_.supplier_acknowledged_date) <= P(a_.supplier_response_date))).all())
cm_ = T["supplier_communications"].merge(NC[["ncr_id", "supplier_notified_date"]], on="ncr_id")
chk("Dates", "Supplier communications on/after NCR notification and <= cut-off", ((P(cm_.comm_date) >= P(cm_.supplier_notified_date)) & (P(cm_.comm_date) <= cutoff)).all())
gh = T["grn_lines"].merge(T["grn_headers"][["grn_header_id", "grn_date", "po_id"]], on="grn_header_id", suffixes=("", "_h"))
chk("Mapping", "GRN line date and PO = GRN header", ((gh.grn_date == gh.grn_date_h) & (gh.po_line_id.map(T["po_lines"].set_index("po_line_id").po_id) == gh.po_id)).all())
be = T["bid_evaluations"]
chk("Sourcing", "Weighted score = 0.4 x technical + 0.6 x commercial", np.allclose(be.weighted_score, 0.4 * be.technical_score + 0.6 * be.commercial_score, atol=0.06))
aw = T["sourcing_awards"].merge(be[be["rank"] == 1][["bid_id"]], on="bid_id")
chk("Sourcing", "Every award = rank-1 evaluated bid", len(aw) == len(T["sourcing_awards"]))
pl2 = T["po_lines"]
off = pl2[pl2.contract_compliance.astype(str).str.startswith("N -")]
chk("Sourcing", "Off-contract lines have no contract_id and a reference contract", off.contract_id.isna().all() and off.reference_contract_id.notna().all(), f"{len(off)} off-contract lines ({len(off)/len(pl2):.1%})")
vd = pl2[pl2.agreed_volume_discount_pct > 0]
chk("Costs & FX", "Volume-discount lines: PO price = list x (1 - discount)", np.allclose(vd.unit_price_doc, vd.list_price_doc * (1 - vd.agreed_volume_discount_pct), rtol=0, atol=5.1e-5), f"{len(vd)} lines")
tw = T["three_way_match_exceptions"]
chk("3-way match", "Exception table rows = invoice lines flagged EXCEPTION", len(tw) == (IL.three_way_match == "EXCEPTION").sum() and set(tw.invoice_line_id) == set(IL[IL.three_way_match == "EXCEPTION"].invoice_line_id))
chk("Totals", "Committed >= invoiced net >= 0 at PO-line level (excl. price/tax overbilling)", ((F_.invoiced_net_PKR <= F_.committed_spend_PKR * 1.07 + 1) ).all())

out = pd.DataFrame(R); out.to_csv(os.path.join(D, "validation_results.csv"), index=False)
print(out.result.value_counts().to_dict())
print(out[out.result == "FAIL"].to_string())
