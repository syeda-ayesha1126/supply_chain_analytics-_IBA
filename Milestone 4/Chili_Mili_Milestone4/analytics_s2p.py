"""Milestone 4 analytics (Steps 3-8): KPIs, scorecards, segmentation, LP sourcing decision, five scenarios.
python -I analytics_s2p.py <data_dir> <out_dir>
Every KPI is computed at its documented grain (see docs/kpi_catalogue.md). Uses pandas, numpy, scipy (HiGHS LP). Seed 42.
"""
import sys, os, json, numpy as np, pandas as pd
from scipy.optimize import linprog
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
np.random.seed(42)
r = lambda t: pd.read_csv(os.path.join(D, t + ".csv"), low_memory=False)
F = r("p2p_po_line_fact"); G = r("grn_lines"); IL = r("invoice_lines"); IH = r("invoice_headers"); AL = r("payment_allocations"); PY = r("payment_headers")
N = r("ncr_cases"); C = r("capa_corrective_actions"); CT = r("contracts_price_agreements"); AW = r("sourcing_awards"); RQ = r("rfq_events"); BE = r("bid_evaluations")
BI = r("supplier_bids"); SUP = r("supplier_master"); MM = r("materials_machines"); PRH = r("pr_headers"); PRL = r("pr_lines"); POH = r("po_headers"); TW = r("three_way_match_exceptions")
CDN = r("credit_debit_notes"); COM = r("supplier_communications")
MAT = MM[MM.record_type == "material"].set_index("material_id"); S = SUP.set_index("supplier_id")
CUT = pd.Timestamp("2026-06-28"); COC = 0.12; HOLD = 0.22
for c in ["issue_date", "promised_date", "first_grn_date", "last_grn_date", "last_payment_date", "pr_line_date", "pr_line_approval_date", "first_invoice_date", "required_by_date", "approved_date"]:
    F[c] = pd.to_datetime(F[c])
recv = F[F.grn_count > 0]
K = []
def k(step, name, val, unit, grain, formula):
    K.append(dict(step=step, kpi=name, value=round(float(val), 4) if pd.notna(val) else None, unit=unit, grain=grain, formula=formula))

# ---------- Step 3: PR, sourcing, contract compliance ----------
k(3, "PR lines", len(PRL), "count", "PR line", "COUNT(pr_lines)")
k(3, "Median PR line to approval", (F.pr_line_approval_date - F.pr_line_date).dt.days.median(), "days", "PO line", "MEDIAN(pr_line_approval_date - pr_line_date)")
k(3, "Required-by date met", (recv.required_by_met_flag == "Y").mean() * 100, "% lines received", "PO line", "lines with last GRN <= required_by / lines received")
rq = RQ.assign(cycle=(pd.to_datetime(AW.set_index("rfq_id").loc[RQ.rfq_id, "award_date"].values) - pd.to_datetime(RQ.issue_date)).dt.days)
k(3, "Median RFQ cycle (issue to award)", rq.cycle.median(), "days", "RFQ event", "MEDIAN(award_date - rfq issue_date)")
k(3, "Average bids per RFQ", RQ.bids_received.mean(), "bids", "RFQ event", "AVG(bids_received)")
k(3, "RFQs with >= 3 bids", (RQ.bids_received >= 3).mean() * 100, "%", "RFQ event", "share of RFQs with 3+ bids")
k(3, "Average technical score of awarded bids", BE[BE["rank"] == 1].technical_score.mean(), "0-100", "bid evaluation", "AVG(technical_score | rank=1)")
k(3, "Awards not at lowest price", (BE[BE["rank"] == 1].commercial_score < 99.99).mean() * 100, "% RFQs", "bid evaluation", "rank-1 bid with commercial score < 100")
nonmro = F[F.material_type != "MRO"]
k(3, "Contract compliance (spend)", nonmro[nonmro.contract_compliance == "Y"].committed_spend_PKR.sum() / nonmro.committed_spend_PKR.sum() * 100, "% of non-MRO spend", "PO line", "on-contract spend / non-MRO committed spend")
k(3, "Off-contract (maverick) spend", nonmro[nonmro.contract_compliance.str.startswith("N")].committed_spend_PKR.sum() / 1e6, "PKR m", "PO line", "SUM(committed | contract_compliance = N)")
off = nonmro[nonmro.contract_compliance.str.startswith("N")]
k(3, "Off-contract price premium paid", ((off.unit_price_PKR - off.negotiated_price_PKR) * off.ordered_qty).sum() / 1e6, "PKR m", "PO line", "SUM((price - contract price) x qty | off-contract)")

# ---------- Step 4: PO, delivery, receipts ----------
k(4, "PO lines", len(F), "count", "PO line", "COUNT(po_lines)")
k(4, "Median PO approval to issue", (F.issue_date - F.approved_date).dt.days.median(), "days", "PO line", "MEDIAN(issue - approved)")
k(4, "Median PR to PO issue", F.pr_to_po_days.median(), "days", "PO line", "MEDIAN(issue_date - pr_line_date)")
k(4, "Lines with partial receipts", (F.grn_count > 1).mean() * 100, "% lines", "PO line", "lines with grn_count > 1")
k(4, "Open PO lines", (F.line_status != "closed").sum(), "count", "PO line", "line_status <> closed")
k(4, "Open order value (pending qty)", (F.pending_qty * F.unit_price_PKR).sum() / 1e6, "PKR m", "PO line", "SUM(pending_qty x unit_price_PKR)")
k(4, "Accepted qty rate (value)", (F.accepted_qty * F.unit_price_PKR).sum() / ((F.accepted_qty + F.rejected_qty) * F.unit_price_PKR).sum() * 100, "% received value", "PO line", "accepted value / received value")

# ---------- Step 5: quality / NCR ----------
for c in ["supplier_notified_date", "supplier_acknowledged_date", "supplier_response_date"]: N[c] = pd.to_datetime(N[c])
cl = C.merge(N[["ncr_id", "supplier_notified_date"]], on="ncr_id"); cl["closed_date"] = pd.to_datetime(cl.closed_date)
k(5, "NCRs per 100 GRN lines", len(N) / len(G) * 100, "per 100", "NCR / GRN line", "COUNT(ncr) / COUNT(grn_lines) x 100")
k(5, "Median NCR notify to acknowledgement", (N.supplier_acknowledged_date - N.supplier_notified_date).dt.days.median(), "days", "NCR", "MEDIAN(ack - notified)")
k(5, "Median NCR notify to response", (N.supplier_response_date - N.supplier_notified_date).dt.days.median(), "days", "NCR", "MEDIAN(response - notified)")
k(5, "Median NCR notify to resolution (CAPA closed)", (cl.closed_date - cl.supplier_notified_date).dt.days.median(), "days", "CAPA", "MEDIAN(capa closed - notified)")
k(5, "NCRs unresolved at cut-off", (N.status != "closed").sum(), "count", "NCR", "status <> closed")
k(5, "NCRs with no supplier response", N.supplier_response_date.isna().sum(), "count", "NCR", "response date blank")

# ---------- Step 6: discounts, invoices, payments ----------
k(6, "Agreed volume discount value (PO)", ((F.list_price_doc - F.unit_price_doc) * F.ordered_qty * F.fx_rate).sum() / 1e6, "PKR m", "PO line", "SUM((list - net price) x qty x fx)")
vd = TW[TW.exception_code == "VOLUME_DISCOUNT_NOT_APPLIED"]
fxm = IL.set_index("invoice_line_id").net_amount_PKR / IL.set_index("invoice_line_id").net_amount_doc.replace(0, np.nan)
vd = vd.assign(v_PKR=vd.price_variance_doc * vd.invoice_line_id.map(fxm).fillna(1))
k(6, "Volume discount not applied on invoice", vd.v_PKR.sum() / 1e6, "PKR m", "3-way exception", "SUM(price variance | VOLUME_DISCOUNT_NOT_APPLIED)")
k(6, "  of which still unrecovered (open)", vd[vd.status != "resolved"].v_PKR.sum() / 1e6, "PKR m", "3-way exception", "same, status open")
k(6, "Billed qty > accepted qty lines", (IL.billed_qty > IL.agreed_qty + 1e-9).sum(), "count", "invoice line", "billed_qty > accepted (agreed) qty")
k(6, "3-way match exception rate", (IL.three_way_match == "EXCEPTION").mean() * 100, "% invoice lines", "invoice line", "EXCEPTION lines / invoice lines")
for code, g in TW.groupby("exception_code"): k(6, f"  exceptions: {code}", len(g) / len(IL) * 100, "% invoice lines", "3-way exception", "count by code / invoice lines")
k(6, "Credit notes", CDN[CDN.note_type == "credit note"].amount_PKR.sum() / 1e6, "PKR m", "note", "SUM(credit notes)")
k(6, "Debit notes", CDN[CDN.note_type == "debit note"].amount_PKR.sum() / 1e6, "PKR m", "note", "SUM(debit notes)")
k(6, "Partial-payment allocations", (AL.partial_flag == "Y").mean() * 100, "% allocations", "allocation", "partial_flag = Y")
k(6, "Payments after due date", (AL.days_after_due > 0).mean() * 100, "% allocations", "allocation", "days_after_due > 0")
k(6, "Avg days late (late payments)", AL[AL.days_after_due > 0].days_after_due.mean(), "days", "allocation", "AVG(days_after_due | > 0)")
paid = AL.groupby("invoice_line_id").allocated_PKR.sum()
IL2 = IL.assign(paid=IL.invoice_line_id.map(paid).fillna(0), payable_PKR=IL.payable_amount_doc * IL.invoice_line_id.map(fxm).fillna(1).values)
IL2["open"] = (IL2.payable_PKR - IL2.paid).clip(lower=0)
IL2["overdue"] = np.where(pd.to_datetime(IL2.due_date) < CUT, IL2.open, 0)
k(6, "Open payables at cut-off", IL2.open.sum() / 1e6, "PKR m", "invoice line", "SUM(payable - allocations)")
k(6, "Overdue balance at cut-off", IL2.overdue.sum() / 1e6, "PKR m", "invoice line", "SUM(open | due_date < cut-off)")
elig = IL2[IL2.discount_available_pct > 0]
avail = (elig.net_amount_PKR * elig.discount_available_pct).sum(); taken = (elig.discount_taken_doc.fillna(0) * elig.invoice_line_id.map(fxm).fillna(1)).sum()
k(6, "Early-payment discount leakage", (avail - taken) / 1e6, "PKR m", "invoice line", "available - taken (2/10 terms)")

# ---------- Step 7: supplier performance, spend, savings ----------
k(7, "OTIF", (recv.otif_flag == "Y").mean() * 100, "% lines received", "PO line", "on time AND accepted >= ordered / lines received")
k(7, "On-time delivery", (recv.on_time_flag == "Y").mean() * 100, "% lines received", "PO line", "last GRN <= promised")
k(7, "Lead-time variance mean (actual - promised)", recv.lead_time_variance_days.mean(), "days", "PO line", "AVG(po_to_grn - promised_lead)")
k(7, "Lead-time variance std dev", recv.lead_time_variance_days.std(), "days", "PO line", "STDEV")
k(7, "Quality acceptance (qty lines without rejection)", (recv.rejected_qty == 0).mean() * 100, "% lines received", "PO line", "lines with rejected_qty = 0")
ss = F.groupby("supplier_id").committed_spend_PKR.sum().sort_values(ascending=False); sh = ss / ss.sum()
k(7, "Top-5 supplier spend share", sh.head(5).sum() * 100, "%", "supplier", "top-5 committed / total")
k(7, "Supplier HHI", (sh.mul(100) ** 2).sum(), "0-10,000", "supplier", "SUM(share%^2)")
k(7, "Committed spend", F.committed_spend_PKR.sum() / 1e6, "PKR m (ex-tax)", "PO line", "SUM(line_value_PKR)")
k(7, "Invoiced spend (net)", F.invoiced_net_PKR.sum() / 1e6, "PKR m (ex-tax)", "PO line", "SUM(invoice net PKR)")
k(7, "Invoiced spend (gross incl. 18% tax)", F.invoiced_gross_PKR.sum() / 1e6, "PKR m (incl. tax)", "PO line", "SUM(invoice gross PKR)")
k(7, "Paid", F.paid_PKR.sum() / 1e6, "PKR m (incl. tax, net of notes/discount)", "PO line", "SUM(allocations)")
k(7, "PPV vs BOM v1.0 standard", F.ppv_PKR.sum() / 1e6, "PKR m", "PO line", "SUM((price - std) x qty)")
k(7, "PPV % of standard", F.ppv_PKR.sum() / (F.committed_spend_PKR - F.ppv_PKR).sum() * 100, "%", "PO line", "PPV / standard value")
k(7, "Negotiated savings", F.negotiated_savings_PKR.sum() / 1e6, "PKR m", "PO line", "SUM((baseline - negotiated net price) x ordered)")
k(7, "Realised savings (as invoiced)", F.realised_savings_PKR.sum() / 1e6, "PKR m", "PO line", "SUM((baseline - invoiced price) x invoiced qty)")
k(7, "Savings leakage", F.savings_leakage_PKR.sum() / 1e6, "PKR m", "PO line", "SUM((invoiced - negotiated price) x invoiced qty)")
KP = pd.DataFrame(K); KP.to_csv(os.path.join(O, "kpi_results.csv"), index=False)

# ---------- supplier scorecard ----------
sc = F.groupby("supplier_id").agg(spend_PKR=("committed_spend_PKR", "sum"), po_lines=("po_line_id", "count"), ppv_PKR=("ppv_PKR", "sum")).join(
    recv.groupby("supplier_id").agg(otif_pct=("otif_flag", lambda x: (x == "Y").mean() * 100), ltv_mean=("lead_time_variance_days", "mean"), ltv_sd=("lead_time_variance_days", "std"),
                                    quality_accept_pct=("rejected_qty", lambda x: (x == 0).mean() * 100))).join(
    N.groupby("supplier_id").ncr_id.count().rename("ncrs")).join(
    IL.merge(F[["po_line_id", "supplier_id"]], on="po_line_id").groupby("supplier_id").three_way_match.apply(lambda x: (x == "MATCHED").mean() * 100).rename("invoice_accuracy_pct")).fillna(0)
sc["ppv_pct"] = sc.ppv_PKR / (sc.spend_PKR - sc.ppv_PKR) * 100
sc["score_0_100"] = (0.35 * sc.otif_pct + 0.30 * sc.quality_accept_pct + 0.15 * sc.invoice_accuracy_pct + 0.20 * (100 - (sc.ppv_pct.clip(-10, 20) + 10) * 100 / 30)).round(1)
sc["grade"] = pd.cut(sc.score_0_100, [-1, 60, 75, 85, 101], labels=["D", "C", "B", "A"]).astype(str)
sc = sc.join(S[["supplier_name", "origin", "country", "category", "payment_terms"]]).sort_values("spend_PKR", ascending=False)
sc.reset_index().to_csv(os.path.join(O, "supplier_scorecard.csv"), index=False)

# ---------- material dependency + Kraljic segmentation ----------
mp = F.groupby("material_id").agg(spend_PKR=("committed_spend_PKR", "sum"), suppliers_used=("supplier_id", "nunique"),
                                  otd_pct=("on_time_flag", lambda x: (x[x.isin(["Y", "N"])] == "Y").mean() * 100), avg_po_to_grn=("po_to_grn_days", "mean")).reset_index()
mp["top_supplier_share"] = mp.material_id.map(F.groupby(["material_id", "supplier_id"]).committed_spend_PKR.sum().groupby(level=0).apply(lambda s: s.max() / s.sum()))
mp = mp.join(MAT[["name", "type", "import_flag", "criticality_class", "lead_high_days"]], on="material_id")
mp["supply_risk_0_100"] = (35 * mp.top_supplier_share + 20 * (mp.import_flag == "Y") + 20 * mp.criticality_class.map({"A": 1, "B": .5, "C": .1}) +
                           15 * (mp.lead_high_days.clip(upper=60) / 60) + 10 * (1 - mp.otd_pct.fillna(100) / 100)).round(1)
mp["spend_share_pct"] = mp.spend_PKR / mp.spend_PKR.sum() * 100
hi_imp = mp.spend_share_pct >= mp.spend_share_pct.quantile(0.70); hi_risk = mp.supply_risk_0_100 >= 55
mp["kraljic_segment"] = np.select([hi_imp & hi_risk, hi_imp & ~hi_risk, ~hi_imp & hi_risk], ["Strategic", "Leverage", "Bottleneck"], "Non-critical")
mp["recommended_strategy"] = mp.kraljic_segment.map({"Strategic": "Dual-source (max 70% to one supplier), 12-month contract, joint quality plan",
                                                     "Leverage": "Competitive tender, volume discount, strict invoice discount control",
                                                     "Bottleneck": "Qualify 2nd source, raise safety stock / consignment, long-lead spares pool",
                                                     "Non-critical": "Catalogue / blanket order, automate PR-to-PO"})
mp.sort_values("spend_PKR", ascending=False).to_csv(os.path.join(O, "material_segmentation.csv"), index=False)

# ---------- Step 8: LP sourcing decision + 5 scenarios ----------
# Scope: non-MRO materials with >= 2 qualified bidders in the latest RFQ cycle. Volume = trailing-12-month ordered qty.
last = RQ[RQ.rfq_id.str.startswith("RFQ-4-")]
bb = BI.merge(BE[["bid_id", "technical_score", "technically_qualified"]], on="bid_id").merge(last[["rfq_id", "material_id"]], on="rfq_id")
bb = bb[bb.technically_qualified == "Y"].join(S[["origin", "on_time_prob", "defect_prob"]], on="supplier_id")
V = F[F.issue_date > CUT - pd.Timedelta(days=365)].groupby("material_id").ordered_qty.sum()
LEAD_SS_WEEKS = 2.0; OUT_WEEKS = 8; EMERG = 0.25; LATE_COST = 0.03; DEF_COST = 1.5; MARGIN = 4.0   # ASSUMED (margin PKR/pouch-eq, range 2-6)
AWD4 = {m: AW[AW.rfq_id == f"RFQ-4-{m}"].supplier_id.iloc[0] for m in bb.material_id.unique()}
_sp = pd.Series({m: V.get(m, 0) * bb[(bb.material_id == m) & (bb.supplier_id == s_)].bid_price_PKR.mean() for m, s_ in AWD4.items()})
FAIL_SUP = pd.Series({s_: _sp[[m for m, x in AWD4.items() if x == s_]].sum() for s_ in set(AWD4.values())}).idxmax()   # largest awarded supplier by annual value
BOMF = r("product_bom").set_index("component_id").gross_factor_per_pouch
def unit_cost(row, fx=1.0, mat=1.0, defect=1.0, lead=1.0):
    p = row.bid_price_PKR * mat * (fx if row.origin == "INT" else 1.0)
    late_p = min(1, (1 - row.on_time_prob) * lead)
    return p * (1 + DEF_COST * row.defect_prob * defect + LATE_COST * late_p * 10 * 0.1) + p * HOLD * (row.bid_lead_days * lead / 365) * 0.5
def plan(mat_rows, vol, cap_share, **kw):
    c = np.array([unit_cost(r_, **kw) for r_ in mat_rows.itertuples()])
    n = len(c); ub = [(0, cap_share * vol)] * n
    res = linprog(c, A_eq=[np.ones(n)], b_eq=[vol], bounds=ub, method="highs")
    return res.x, c
def evaluate(policy, fx=1.0, mat=1.0, defect=1.0, lead=1.0, fail=False):
    tot_cost = 0; short_qty_cm = 0; rows = []
    for m, g in bb.groupby("material_id"):
        if m not in V.index or len(g) < 2: continue
        vol = V[m]; g = g.reset_index(drop=True)
        cap = 1.0 if policy == "baseline" else (0.7 if m in set(mp[mp.kraljic_segment.isin(["Strategic", "Bottleneck"])].material_id) else 1.0)
        crit = m in set(mp[mp.kraljic_segment.isin(["Strategic", "Bottleneck"])].material_id)
        if policy in ("baseline", "buffer"):
            aw = AW[AW.rfq_id == f"RFQ-4-{m}"].supplier_id.iloc[0]; x = np.where(g.supplier_id == aw, vol, 0.0)
            c = np.array([unit_cost(r_, fx, mat, defect, lead) for r_ in g.itertuples()])
        else:
            x0, _ = plan(g, vol, cap)       # decision made on base assumptions, then stressed
            x = x0; c = np.array([unit_cost(r_, fx, mat, defect, lead) for r_ in g.itertuples()])
        cost = float((x * c).sum())
        ss_weeks = LEAD_SS_WEEKS + (OUT_WEEKS - LEAD_SS_WEEKS if (policy == "buffer" and crit) else 0)
        if policy == "buffer" and crit: cost += (OUT_WEEKS - LEAD_SS_WEEKS) / 52 * vol * float((x * c).sum() / vol) * HOLD   # extra buffer stock holding cost
        # supplier failure: largest-share supplier out for OUT_WEEKS; others surge up to +30% of their volume or 30% of total if 0
        lost = 0.0
        if fail and (g.supplier_id == FAIL_SUP).any() and x[int(np.where(g.supplier_id == FAIL_SUP)[0][0])] > 0:
            j = int(np.where(g.supplier_id == FAIL_SUP)[0][0]); out_q = x[j] * OUT_WEEKS / 52
            cover = vol * ss_weeks / 52
            surge = sum(max(x[i] * 0.30, 0) for i in range(len(x)) if i != j) * OUT_WEEKS / 52 if policy != "baseline" or len(x) > 1 else 0
            surge = surge if policy == "improved" else 0.0     # single-source policies: no qualified running alternate
            lost = max(0.0, out_q - cover - surge)
            cost += lost * c.min() * EMERG   # emergency spot-buy premium on recovered shortfall
            if pd.notna(BOMF.get(m, np.nan)): cost += lost / BOMF[m] * MARGIN   # lost contribution while line waits
        tot_cost += cost
        fpp = F[(F.material_id == m) & (F.demand_source == "CHILI_MILI")]
        factor = BOMF.get(m, np.nan)
        cm_share = fpp.ordered_qty.sum() / max(1e-9, F[F.material_id == m].ordered_qty.sum())
        if fail and pd.notna(factor): short_qty_cm += lost * cm_share / factor
        rows.append(dict(material_id=m, volume_12m=vol, cost_PKR=cost, top_share=x.max() / vol, suppliers_used=int((x > 1e-6).sum()), shortfall_qty=lost))
    return tot_cost, short_qty_cm, pd.DataFrame(rows)
SCEN = [("Baseline assumptions", {}), (f"Supplier failure ({FAIL_SUP} out 8 weeks)", {"fail": True}), ("FX +15% (imported lines)", {"fx": 1.15}),
        ("Material cost +12%", {"mat": 1.12}), ("Defect rate doubles", {"defect": 2.0}), ("Promised lead time +25%", {"lead": 1.25})]
out = []; detail = []
for name, kw in SCEN:
    for pol in ["baseline", "improved", "buffer"]:
        cst, short, det = evaluate(pol, **kw)
        det["scenario"] = name; det["policy"] = pol; detail.append(det)
        otif_base = (recv.otif_flag == "Y").mean() * 100
        f_ = {"baseline": 1.0, "improved": 0.5, "buffer": 0.4}[pol]   # ASSUMED share of lead/defect shock reaching OTIF
        otif = otif_base * (1 - 0.25 * (kw.get("lead", 1) - 1) * f_) * (1 - 0.01 * (kw.get("defect", 1) - 1) * f_)
        out.append(dict(scenario=name, policy=pol, annual_cost_PKR_m=cst / 1e6, chili_mili_pouches_at_risk=short, expected_OTIF_pct=otif))
SC = pd.DataFrame(out)
SC["delta_cost_vs_baseline_policy_PKR_m"] = SC.annual_cost_PKR_m - SC.groupby("scenario").annual_cost_PKR_m.transform(lambda s: s.iloc[0])
SC.round(3).to_csv(os.path.join(O, "scenario_baseline_vs_improved.csv"), index=False)
pd.concat(detail).round(3).to_csv(os.path.join(O, "scenario_material_detail.csv"), index=False)
# reversal analysis: improved-policy premium vs avoided failure cost -> break-even outage probability, and break-even 2nd-source premium
b0, _, _ = evaluate("baseline"); i0, _, _ = evaluate("improved"); bf, sb, _ = evaluate("baseline", fail=True); i_f, si, _ = evaluate("improved", fail=True)
u0, _, _ = evaluate("buffer"); uf, su, _ = evaluate("buffer", fail=True); ufx, _, _ = evaluate("buffer", fx=1.15); ifx, _, _ = evaluate("improved", fx=1.15); bfx, _, _ = evaluate("baseline", fx=1.15)
premium = i0 - b0; avoided = (bf - b0) - (i_f - i0)
rev = dict(failed_supplier=FAIL_SUP, failed_supplier_name=S.loc[FAIL_SUP, "supplier_name"], materials_hit=[m for m, s_ in AWD4.items() if s_ == FAIL_SUP],
           improved_policy_premium_PKR_m=premium / 1e6, avoided_failure_cost_PKR_m_per_event=avoided / 1e6,
           break_even_failure_probability_per_year=(premium / avoided) if avoided > 0 else None,
           pouches_at_risk_baseline=sb, pouches_at_risk_improved=si,
           margin_break_even_PKR_per_pouch_at_10pct_failure_prob=None,
           buffer_policy_premium_PKR_m=(u0 - b0) / 1e6, buffer_avoided_failure_cost_PKR_m=((bf - b0) - (uf - u0)) / 1e6, pouches_at_risk_buffer=su,
           buffer_break_even_failure_probability=((u0 - b0) / ((bf - b0) - (uf - u0))) if (bf - b0) - (uf - u0) > 0 else None,
           premium_under_fx15_PKR_m=dict(improved=(ifx - bfx) / 1e6, buffer=(ufx - bfx) / 1e6),
           reversal_conditions=["Annual probability of an 8-week outage at the main supplier below the break-even value",
                                "Second source price premium rising so that premium exceeds avoided failure cost",
                                "Safety stock raised above ~ (8 - 2) weeks for single-sourced items (removes shortfall)",
                                "Defect rate of the second source > 2x main supplier (quality cost offsets resilience)"])
# margin at which improved breaks even if annual outage probability = 10%
def be_margin(prob=0.10):
    global MARGIN
    keep = MARGIN; lo, hi = 0.0, 50.0
    for _ in range(40):
        MARGIN = (lo + hi) / 2
        b0_, _, _ = evaluate("baseline"); i0_, _, _ = evaluate("improved"); bf_, _, _ = evaluate("baseline", fail=True); if_, _, _ = evaluate("improved", fail=True)
        gain = prob * ((bf_ - b0_) - (if_ - i0_)) - (i0_ - b0_)
        lo, hi = (lo, MARGIN) if gain > 0 else (MARGIN, hi)
    MARGIN = keep; return (lo + hi) / 2
rev["margin_break_even_PKR_per_pouch_at_10pct_failure_prob"] = be_margin()
json.dump(rev, open(os.path.join(O, "reversal_analysis.json"), "w"), indent=2, default=float)
# monthly trend
F.assign(month=F.issue_date.dt.to_period("M").astype(str)).groupby(["month", "origin"]).agg(committed_PKR=("committed_spend_PKR", "sum"), invoiced_net_PKR=("invoiced_net_PKR", "sum"),
    paid_PKR=("paid_PKR", "sum"), ppv_PKR=("ppv_PKR", "sum"), lines=("po_line_id", "count"), otif_pct=("otif_flag", lambda x: (x == "Y").mean() * 100)).reset_index().to_csv(os.path.join(O, "monthly_trend.csv"), index=False)
pd.set_option("display.width", 220); pd.set_option("display.max_colwidth", 60)
print(KP[["step", "kpi", "value", "unit"]].to_string(index=False)); print(SC.round(2).to_string(index=False)); print(json.dumps(rev, indent=1, default=float))
print(mp.kraljic_segment.value_counts().to_dict()); print(sc.grade.value_counts().to_dict())
