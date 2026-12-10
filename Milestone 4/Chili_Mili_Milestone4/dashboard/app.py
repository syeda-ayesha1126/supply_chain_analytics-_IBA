"""Chili Mili Source-to-Pay decision dashboards (BOM v1.0) - Streamlit.
IBA MGT-353 Milestone 4. Illustrative model built from public information and synthetic data. Not company internal data.
Run:  pip install -r requirements.txt
      streamlit run dashboard/app.py -- --data data --analytics analytics
"""
import argparse, os, json
import numpy as np, pandas as pd, altair as alt, streamlit as st

ap = argparse.ArgumentParser(); ap.add_argument("--data", default="data"); ap.add_argument("--analytics", default="analytics")
args, _ = ap.parse_known_args()
HERE = os.path.dirname(os.path.abspath(__file__))
def path(p): return p if os.path.isabs(p) or os.path.exists(p) else os.path.join(HERE, "..", p)
DATA, AN = path(args.data), path(args.analytics)
CUT = pd.Timestamp("2026-06-28")
LABEL = "Illustrative model built from public information and synthetic data. Not company internal data."
st.set_page_config(page_title="Chili Mili S2P Dashboards", layout="wide")

@st.cache_data
def load():
    r = lambda t: pd.read_csv(os.path.join(DATA, t + ".csv"), low_memory=False)
    F = r("p2p_po_line_fact")
    for c in ["issue_date", "promised_date", "first_grn_date", "last_grn_date", "last_payment_date", "pr_line_date", "first_invoice_date", "required_by_date"]:
        F[c] = pd.to_datetime(F[c])
    sup = r("supplier_master"); mm = r("materials_machines"); mat = mm[mm.record_type == "material"]
    F = F.merge(sup[["supplier_id", "supplier_name", "category", "country"]], on="supplier_id", how="left").merge(mat[["material_id", "name", "criticality_class", "import_flag"]], on="material_id", how="left")
    IL = r("invoice_lines").merge(r("invoice_headers")[["invoice_id", "invoice_date"]], on="invoice_id"); IL["due_date"] = pd.to_datetime(IL.due_date)
    AL = r("payment_allocations"); N = r("ncr_cases"); N["supplier_notified_date"] = pd.to_datetime(N.supplier_notified_date)
    TW = r("three_way_match_exceptions"); G = r("grn_lines"); BC = r("product_bom")
    A = {t: pd.read_csv(os.path.join(AN, t + ".csv")) for t in ["supplier_scorecard", "material_segmentation", "scenario_baseline_vs_improved", "kpi_results"]}
    REV = json.load(open(os.path.join(AN, "reversal_analysis.json")))
    return F, IL, AL, N, TW, G, BC, A, REV
F0, IL0, AL0, N0, TW0, G0, BC, A, REV = load()

st.sidebar.title("Slicers")
d0, d1 = st.sidebar.date_input("PO issue date", (F0.issue_date.min().date(), F0.issue_date.max().date()))
src = st.sidebar.multiselect("Demand source", sorted(F0.demand_source.unique()), default=sorted(F0.demand_source.unique()))
org = st.sidebar.multiselect("Supplier origin", ["DOM", "INT"], default=["DOM", "INT"])
typ = st.sidebar.multiselect("Material type", sorted(F0.material_type.unique()), default=sorted(F0.material_type.unique()))
cat = st.sidebar.multiselect("Supplier category (blank = all)", sorted(F0.category.unique()))
F = F0[(F0.issue_date.dt.date >= d0) & (F0.issue_date.dt.date <= d1) & F0.demand_source.isin(src) & F0.origin.isin(org) & F0.material_type.isin(typ)]
if cat: F = F[F.category.isin(cat)]
keep = set(F.po_line_id)
IL = IL0[IL0.po_line_id.isin(keep)]; AL = AL0[AL0.invoice_line_id.isin(IL.invoice_line_id)]; G = G0[G0.po_line_id.isin(keep)]
N = N0[N0.grn_line_id.isin(G.grn_line_id)]; TW = TW0[TW0.po_line_id.isin(keep)]
st.sidebar.caption(f"{len(F):,} of 10,000 PO lines · BOM v1.0 · seed 42")
st.sidebar.info("All totals are computed on p2p_po_line_fact (one row per PO line). Receipt, invoice and payment rows are restricted to the filtered PO lines and aggregated per line, so spend is never double-counted.")

recv = F[F.grn_count > 0]
pct = lambda s: f"{s * 100:.1f}%" if pd.notna(s) else "–"
pkr = lambda v: f"{v / 1e6:,.1f}m"
fxm = (IL.net_amount_PKR / IL.net_amount_doc.replace(0, np.nan)).fillna(1)
paid = AL.groupby("invoice_line_id").allocated_PKR.sum()
IL = IL.assign(open=(IL.payable_amount_doc * fxm - IL.invoice_line_id.map(paid).fillna(0)).clip(lower=0))
overdue = IL[IL.due_date < CUT].open.sum()
monthly = F.assign(m=F.issue_date.dt.to_period("M").dt.to_timestamp())
nonmro = F[F.material_type != "MRO"]
compliance = nonmro[nonmro.contract_compliance == "Y"].committed_spend_PKR.sum() / max(1, nonmro.committed_spend_PKR.sum())
def bar(df, x, y, title=None, color=None, sort="-x"):
    enc = dict(x=alt.X(x, title=title), y=alt.Y(y, sort=sort, title=None), tooltip=list(df.columns))
    if color: enc["color"] = color
    return alt.Chart(df).mark_bar().encode(**enc)
def box(kind, text): (st.success if kind == "rec" else st.info)(("**Recommendation:** " if kind == "rec" else "**Insight:** ") + text)

st.title("Candyland Chili Mili – Procurement & Sourcing Decision Dashboards")
st.warning(LABEL)
tab_pm, tab_coo, tab_ceo = st.tabs(["Procurement Manager", "COO", "CEO"])

with tab_pm:
    st.caption(LABEL)
    c = st.columns(7)
    c[0].metric("Median PR→PO (days)", f"{F.pr_to_po_days.median():.0f}")
    c[1].metric("Committed (PKR)", pkr(F.committed_spend_PKR.sum()))
    c[2].metric("PPV vs std (PKR)", pkr(F.ppv_PKR.sum()), delta_color="inverse")
    c[3].metric("Realised savings (PKR)", pkr(F.realised_savings_PKR.sum()), f"leakage PKR {pkr(F.savings_leakage_PKR.sum())}", delta_color="off")
    c[4].metric("Contract compliance", pct(compliance))
    c[5].metric("OTIF", pct((recv.otif_flag == "Y").mean()))
    c[6].metric("3-way exceptions", pct((IL.three_way_match == "EXCEPTION").mean()))
    l, r = st.columns([3, 2])
    with l:
        st.subheader("Trend – off-contract spend and PPV by month (PKR)")
        mt = monthly.groupby("m").apply(lambda g: pd.Series({"off_contract": g[g.contract_compliance.str.startswith("N")].committed_spend_PKR.sum(), "ppv": g.ppv_PKR.sum()}), include_groups=False).reset_index().melt("m")
        st.altair_chart(alt.Chart(mt).mark_line(point=True).encode(x=alt.X("m:T", title="PO month"), y=alt.Y("value:Q", title="PKR"), color="variable:N", tooltip=["m:T", "variable", alt.Tooltip("value:Q", format=",.0f")]), width="stretch")
        st.subheader("Spend by supplier category (PKR)")
        st.altair_chart(bar(F.groupby("category").committed_spend_PKR.sum().reset_index(), "committed_spend_PKR:Q", "category:N", "PKR"), width="stretch")
    with r:
        st.subheader("Exceptions – invoice mismatch by cause")
        st.altair_chart(bar(TW.groupby("exception_code").size().reset_index(name="lines"), "lines:Q", "exception_code:N", "invoice lines"), width="stretch")
        st.subheader("Sourcing competitiveness")
        sc = A["supplier_scorecard"]; sc = sc[sc.supplier_id.isin(F.supplier_id)]
        st.dataframe(sc[["supplier_id", "supplier_name", "origin", "spend_PKR", "otif_pct", "quality_accept_pct", "invoice_accuracy_pct", "ppv_pct", "score_0_100", "grade"]].round(1), hide_index=True, width="stretch", height=260)
    st.subheader("Exception list – open NCRs and blocked invoices")
    e1, e2 = st.columns(2)
    e1.dataframe(N[N.status != "closed"][["ncr_id", "supplier_id", "material_id", "severity", "defect_narrative", "supplier_notified_date", "response_narrative", "status"]], hide_index=True, width="stretch", height=220)
    e2.dataframe(TW[TW.status != "resolved"][["exception_id", "supplier_id", "exception_code", "total_variance_doc", "detected_date", "status"]], hide_index=True, width="stretch", height=220)
    box("ins", f"{pct((IL.three_way_match == 'EXCEPTION').mean())} of invoice lines fail 3-way match; billing rejected quantities and volume discounts not applied are the top causes. Off-contract buying is {pct(1 - compliance)} of non-MRO spend.")
    box("rec", "Block invoices automatically when billed qty > accepted qty or price ≠ PO net price, and stop PR-to-PO conversion for BOM materials without an active contract.")

with tab_coo:
    st.caption(LABEL)
    c = st.columns(6)
    c[0].metric("Required-by met", pct((recv.required_by_met_flag == "Y").mean()))
    c[1].metric("Open PO lines", f"{(F.line_status != 'closed').sum():,}")
    c[2].metric("Lead-time variance (d)", f"{recv.lead_time_variance_days.mean():+.2f}")
    c[3].metric("Quality acceptance", pct((recv.rejected_qty == 0).mean()))
    mro = F[F.material_type == "MRO"]; mr = mro[mro.grn_count > 0]
    c[4].metric("Critical spares on-time", pct((mr[mr.criticality_class == "A"].on_time_flag == "Y").mean()))
    c[5].metric("Open NCRs", f"{(N.status != 'closed').sum():,}")
    l, r = st.columns(2)
    with l:
        st.subheader("Trend – OTIF and required-by met by month")
        tr = monthly[monthly.grn_count > 0].groupby("m").agg(otif=("otif_flag", lambda x: (x == "Y").mean() * 100), required_by_met=("required_by_met_flag", lambda x: (x == "Y").mean() * 100)).reset_index().melt("m")
        st.altair_chart(alt.Chart(tr).mark_line(point=True).encode(x=alt.X("m:T", title="PO month"), y=alt.Y("value:Q", scale=alt.Scale(domain=[60, 100]), title="%"), color="variable:N"), width="stretch")
    with r:
        st.subheader("Supply-continuity risk by material (Kraljic)")
        mp = A["material_segmentation"].sort_values("supply_risk_0_100", ascending=False).head(12)
        st.altair_chart(bar(mp[["name", "supply_risk_0_100", "kraljic_segment", "top_supplier_share", "import_flag"]], "supply_risk_0_100:Q", "name:N", "supply risk (0-100)", color="kraljic_segment:N"), width="stretch")
    st.subheader("Exception list – late / open PO lines that delay production (BOM materials first)")
    ol = F[(F.line_status != "closed")].assign(days_past_required=(CUT - F.required_by_date).dt.days)
    ol = ol.assign(bom=ol.bom_component_id.notna()).sort_values(["bom", "days_past_required"], ascending=[False, False])
    st.dataframe(ol[["po_line_id", "supplier_name", "material_id", "name", "pending_qty", "uom", "required_by_date", "days_past_required", "demand_source", "bom_component_id"]], hide_index=True, width="stretch", height=240)
    st.subheader("Critical machine spares (MRO)")
    ms = mro.groupby(["material_id", "name", "criticality_class", "import_flag"]).agg(lines=("po_line_id", "count"), spend_PKR=("committed_spend_PKR", "sum"), median_lead_days=("po_to_grn_days", "median"),
         on_time_pct=("on_time_flag", lambda x: (x[x.isin(["Y", "N"])] == "Y").mean() * 100), open_lines=("line_status", lambda x: (x != "closed").sum())).reset_index().sort_values("median_lead_days", ascending=False)
    st.dataframe(ms.round(1), hide_index=True, width="stretch")
    box("ins", f"Gelatin (RM-003) is single-sourced and ~28% of spend. An 8-week outage at {REV['failed_supplier']} leaves ~{REV['pouches_at_risk_baseline']:,.0f} Chili Mili pouches unproduced with today's 2-week stock (dual-sourcing: {REV['pouches_at_risk_improved']:,.0f}; 8-week buffer: {REV['pouches_at_risk_buffer']:,.0f}).")
    box("rec", "Raise gelatin and other strategic/bottleneck safety stock to 8 weeks, qualify a dormant second gelatin source, and pool imported critical spares (print head, sealing jaw, load cell) with a min of 1 on hand.")

with tab_ceo:
    st.caption(LABEL)
    c = st.columns(6)
    c[0].metric("Committed (PKR)", pkr(F.committed_spend_PKR.sum())); c[1].metric("Invoiced net (PKR)", pkr(F.invoiced_net_PKR.sum())); c[2].metric("Paid incl. tax (PKR)", pkr(F.paid_PKR.sum()))
    sh = F.groupby("supplier_id").committed_spend_PKR.sum(); sh = sh / sh.sum()
    c[3].metric("Top-5 supplier share", pct(sh.nlargest(5).sum())); c[4].metric("Open payables (PKR)", pkr(IL.open.sum())); c[5].metric("Overdue (PKR)", pkr(overdue))
    l, r = st.columns(2)
    with l:
        st.subheader("Trend – committed vs invoiced vs paid (PKR)")
        cv = monthly.groupby("m")[["committed_spend_PKR", "invoiced_net_PKR", "paid_PKR"]].sum().reset_index().melt("m")
        st.altair_chart(alt.Chart(cv).mark_line(point=True).encode(x=alt.X("m:T", title="PO month"), y=alt.Y("value:Q", title="PKR"), color="variable:N"), width="stretch")
    with r:
        st.subheader("Sourcing decision under the five brief scenarios (PKR m / yr)")
        scn = A["scenario_baseline_vs_improved"]
        st.altair_chart(alt.Chart(scn).mark_bar().encode(x=alt.X("delta_cost_vs_baseline_policy_PKR_m:Q", title="cost vs current single-source policy (PKR m / yr; negative = cheaper)"),
                        y=alt.Y("scenario:N", title=None, axis=alt.Axis(labelLimit=260)), yOffset="policy:N", color=alt.Color("policy:N", legend=alt.Legend(orient="bottom")),
                        tooltip=list(scn.columns)).properties(height=330), width="stretch")
    st.subheader("Governance & payment exposure")
    g1, g2 = st.columns(2)
    g1.dataframe(pd.DataFrame({"measure": ["Off-contract spend", "Volume discount not applied (invoices)", "Early-pay discount leakage", "Overdue balance", "Payments after due date"],
                               "value (PKR)": [pkr(nonmro[nonmro.contract_compliance.str.startswith("N")].committed_spend_PKR.sum()), pkr((TW[TW.exception_code == "VOLUME_DISCOUNT_NOT_APPLIED"].price_variance_doc * TW[TW.exception_code == "VOLUME_DISCOUNT_NOT_APPLIED"].invoice_line_id.map(dict(zip(IL.invoice_line_id, fxm))).fillna(1)).sum()),
                                         pkr(((IL.net_amount_PKR * IL.discount_available_pct) - IL.discount_taken_doc.fillna(0) * fxm).where(IL.discount_available_pct > 0, 0).sum()), pkr(overdue), pct((AL.days_after_due > 0).mean())]}), hide_index=True, width="stretch")
    g2.dataframe(scn.round(2), hide_index=True, width="stretch", height=240)
    box("ins", f"Realised savings are {F.realised_savings_PKR.sum() / max(1, F.negotiated_savings_PKR.sum()) * 100:.0f}% of negotiated savings. Dual-sourcing gelatin with an imported second source adds FX exposure (+PKR {REV['premium_under_fx15_PKR_m']['improved']:.2f} m at FX +15%); an 8-week buffer does not.")
    box("rec", f"Approve the 8-week buffer for strategic/bottleneck materials (≈PKR {REV['buffer_policy_premium_PKR_m']:.2f} m/yr; gelatin alone ≈PKR 0.71 m). It pays back if an 8-week outage is more likely than ~{REV['buffer_break_even_failure_probability'] * 100:.0f}% a year (gelatin alone ~12%). Below that probability, or if outages run longer than 8 weeks, the recommendation reverses.")
