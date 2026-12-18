"""Chili Mili Supply Chain Control Tower - IBA MGT-353 Final Capstone 2026.

One decision-support app that reads the outputs of every milestone:
  M1 forecasting -> M2/M4 inventory v1.0 -> M3 network MILP -> M4 procurement -> capstone ML risk register.

Run from the repository root:
    pip install -r requirements.txt
    streamlit run "05- Capstone/control_tower/app.py"

All data SYNTHETIC (seed 42), calibrated to public information. Not Ismail Industries internal data.
Alert thresholds and actions are documented BUSINESS RULES, not mathematical optimisation.
Only the network recommendation (M3) comes from an optimisation model (PuLP MILP).
"""
import json
import os

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

def _find_root():
    """Walk up from this file until the folder that contains 'Milestone 4' is found."""
    p = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(p, "Milestone 4")):
            return p
        parent = os.path.dirname(p)
        if parent == p:
            raise FileNotFoundError("Run this app inside the repository (folder 'Milestone 4' not found).")
        p = parent


ROOT = _find_root()
M4 = os.path.join(ROOT, "Milestone 4", "Chili_Mili_Milestone4")
INV = os.path.join(M4, "01_Inventory_v1.0")
NET = os.path.join(ROOT, "03- Network Sourcing", "outputs")
ML = os.path.dirname(os.path.abspath(__file__)).replace("control_tower", "ml")
CUT = pd.Timestamp("2026-06-28")          # data cut-off ("today" in the dashboard)
FORECAST_WAPE = 6.98                      # M1 best model, holdout WAPE % (01-Forecasting/README.md)
DISCLAIMER = "Synthetic data calibrated to public information. Not Ismail Industries internal data."

st.set_page_config(page_title="Chili Mili Control Tower", page_icon="🌶️", layout="wide")

# ---------------------------------------------------------------- Chilli Milli theme (colours sampled from the brand artwork)
PLUM, PLUM_DARK, CHILLI, CHILLI_ORANGE, MILI = "#92236C", "#641650", "#C42222", "#FF8F29", "#7EC143"
MAGENTA, YELLOW, BLUE, CREAM = "#E30D7D", "#F6D804", "#3D56A5", "#FBF4F8"
FLAME, MAROON, GOLD = CHILLI_ORANGE, PLUM_DARK, YELLOW            # aliases used by the charts below
def bar(df, x, y, color, x_title):
    """Horizontal bar chart in the Chilli Milli style: white card, readable labels, value tooltip."""
    return (alt.Chart(df).mark_bar(color=color, cornerRadiusEnd=4, height=22)
            .encode(x=alt.X(x, title=x_title, axis=alt.Axis(format=",.0f")),
                    y=alt.Y(y, sort="-x", title=None),
                    tooltip=[alt.Tooltip(y), alt.Tooltip(x, format=",.0f")])
            .properties(height=max(220, 34 * len(df)), background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
            .configure_axis(labelColor="#3D0C30", titleColor="#641650", labelFontSize=13, titleFontSize=13,
                            gridColor="#EFE3EA", domainColor="#C9B3C1", labelLimit=320)
            .configure_view(stroke=None))


ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_HERE = os.path.dirname(os.path.abspath(__file__))
_IMG = (".png", ".jpg", ".jpeg", ".webp")
MASCOT = next((os.path.join(d, f) for d in (_HERE, ASSETS) if os.path.isdir(d)
               for f in sorted(os.listdir(d)) if f.lower().endswith(_IMG)), None)   # first image next to app.py (or in assets/)
MASCOT_CREDIT = "Chilli Milli characters © Candyland / Ismail Industries Ltd, used for academic purposes."
st.markdown(f"""
<style>
  .stApp {{ background: {CREAM}; }}
  [data-testid="stSidebar"] {{ background: {PLUM_DARK}; }}
  [data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] h1, [data-testid="stSidebar"] small,
  [data-testid="stSidebar"] [data-testid="stSliderTickBarMin"], [data-testid="stSidebar"] [data-testid="stSliderTickBarMax"],
  [data-testid="stSidebar"] [data-testid="stSliderThumbValue"] {{ color: #FFFFFF !important; }}
  [data-testid="stSidebar"] [data-testid="stSelectbox"] [role="combobox"], [data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div {{ background: #FFFFFF !important; }}
  [data-testid="stSidebar"] [data-testid="stSelectbox"] div, [data-testid="stSidebar"] [data-testid="stSelectbox"] span,
  [data-testid="stSidebar"] [data-testid="stSelectbox"] input {{ color: {PLUM_DARK} !important; -webkit-text-fill-color: {PLUM_DARK} !important; }}
  [data-testid="stSidebar"] [data-testid="stSelectbox"] label, [data-testid="stSidebar"] [data-testid="stSelectbox"] label * {{ color: #FFFFFF !important; -webkit-text-fill-color: #FFFFFF !important; }}
  .cm-stripe {{ display: flex; height: 8px; border-radius: 18px 18px 0 0; overflow: hidden; }}
  .cm-stripe div {{ flex: 1; }}
  .cm-hero {{ background: {PLUM}; border-radius: 0 0 18px 18px; padding: 20px 28px; margin-bottom: 14px; }}
  .cm-hero h1 {{ color: #FFFFFF; margin: 0; font-size: 2.1rem; font-weight: 800; }}
  .cm-hero .c {{ color: {CHILLI_ORANGE}; }} .cm-hero .m {{ color: {MILI}; }}
  .cm-hero p  {{ color: #F7E3EF; margin: 4px 0 0 0; font-size: .95rem; }}
  .cm-chip {{ display:inline-block; border-radius: 999px; padding: 2px 12px; font-weight: 700; font-size: .8rem; margin-right: 6px; }}
  [data-testid="stMetric"] {{ background: #FFFFFF; border-top: 5px solid {PLUM}; border-radius: 0; padding: 12px 14px; }}
  [data-testid="stMetricLabel"] p {{ color: {PLUM_DARK} !important; font-weight: 600; }}
  [data-testid="stMetricValue"] {{ color: {PLUM}; font-weight: 800; }}
  .stTabs [role="tab"] {{ background: #F3DDEA; border-radius: 10px 10px 0 0; padding: 8px 16px; color: {PLUM_DARK}; font-weight: 600; }}
  .stTabs [role="tab"][aria-selected="true"] p {{ color: #FFFFFF !important; }}
  .stTabs [role="tab"][aria-selected="true"] {{ background: {PLUM} !important; color: #FFFFFF !important; }}
  h2, h3 {{ color: {PLUM_DARK} !important; }}
  .stApp [data-testid="stMain"] p, .stApp [data-testid="stMain"] li, .stApp [data-testid="stMain"] strong,
  .stApp [data-testid="stMain"] [data-testid="stCaptionContainer"] {{ color: #3D0C30; }}
  .cm-hero p {{ color: #F7E3EF !important; }}
</style>""", unsafe_allow_html=True)


# ---------------------------------------------------------------- data
@st.cache_data
def load():
    F = pd.read_csv(os.path.join(M4, "data", "p2p_po_line_fact.csv"), low_memory=False,
                    parse_dates=["issue_date", "promised_date", "required_by_date", "last_grn_date"])
    mm = pd.read_csv(os.path.join(M4, "data", "materials_machines.csv"))
    mat = mm[mm.record_type == "material"][["material_id", "name", "criticality_class", "import_flag"]]
    sup = pd.read_csv(os.path.join(M4, "data", "supplier_master.csv"))[["supplier_id", "supplier_name", "category"]]
    F = F.merge(mat, on="material_id", how="left").merge(sup, on="supplier_id", how="left")
    kpi = pd.read_csv(os.path.join(M4, "analytics", "kpi_results.csv"))
    score = pd.read_csv(os.path.join(M4, "analytics", "supplier_scorecard.csv"))
    seg = pd.read_csv(os.path.join(M4, "analytics", "material_segmentation.csv"))
    pol = pd.read_csv(os.path.join(INV, "inventory_policy.csv"))
    mi = pd.read_csv(os.path.join(INV, "material_inventory_daily.csv"), parse_dates=["date"])
    so = pd.read_csv(os.path.join(INV, "stockout_events.csv"), parse_dates=["date"])
    so["lost_production_pouches"] = pd.to_numeric(so.lost_production_pouches, errors="coerce")
    prod = pd.read_csv(os.path.join(INV, "production_daily.csv"), parse_dates=["date"])
    fg = pd.read_csv(os.path.join(INV, "fg_inventory_daily.csv"), parse_dates=["date"])
    net = json.load(open(os.path.join(NET, "key_numbers.json")))
    scen = pd.read_csv(os.path.join(NET, "scenario_results.csv"))
    reg_path = os.path.join(ML, "po_risk_register.csv")
    reg = pd.read_csv(reg_path, parse_dates=["promised_date", "required_by_date"]) if os.path.exists(reg_path) else None
    return F, kpi, score, seg, pol, mi, so, prod, fg, net, scen, reg


F, KPI, SCORE, SEG, POL, MI, SO, PROD, FG, NET, SCEN, REG = load()
k = lambda name: float(KPI.loc[KPI.kpi.str.strip() == name, "value"].iloc[0])
pkr = lambda v: f"PKR {v / 1e6:,.2f}m"

# ---------------------------------------------------------------- scenario sidebar
st.sidebar.title("Executive Decision Challenge")
st.sidebar.caption("Move a lever; every view and alert recalculates.")
demand_up = st.sidebar.slider("Demand change %", -20, 40, 0, 5)
lead_up = st.sidebar.slider("Supplier lead time + days", 0, 21, 0, 1)
service = st.sidebar.select_slider("Target service level (safety stock)", [0.90, 0.95, 0.98, 0.99], value=0.98)
delay_mat = st.sidebar.selectbox("Critical material delayed", ["(none)"] + sorted(POL[POL.procured == "Y"].material_id))
delay_days = st.sidebar.slider("Delay of that material (days)", 0, 30, 0, 1)
st.sidebar.divider()
st.sidebar.caption(DISCLAIMER)
if MASCOT:
    st.sidebar.caption(MASCOT_CREDIT)

Z = {0.90: 1.2816, 0.95: 1.6449, 0.98: 2.0537, 0.99: 2.3263}[service]

# ---------------------------------------------------------------- inventory engine (recomputed live)
last = MI[MI.date == MI.date.max()][["material_id", "closing_qty", "on_order_qty", "std_cost_PKR"]]
P = POL[(POL.procured == "Y") & (POL.type != "MRO")].merge(last, on="material_id")
d = P.avg_daily_usage * (1 + demand_up / 100)
sd = P.sd_daily_usage * (1 + demand_up / 100)
L = P.lead_mean_days + lead_up
P["safety_stock_new"] = Z * np.sqrt(L * sd ** 2 + d ** 2 * P.lead_sd_days ** 2)
P["ROP_new"] = d * L + P.safety_stock_new
P["daily_use_new"] = d
P["position"] = P.closing_qty + P.on_order_qty
P["days_cover"] = P.closing_qty / d
P["below_ROP"] = P.position < P.ROP_new
P["order_now_qty"] = np.where(P.below_ROP, np.maximum(P.order_qty, P.ROP_new - P.position + P.order_qty), 0)
base_inv = ((P.safety_stock + P.order_qty / 2) * P.std_cost_PKR).sum()
new_inv = ((P.safety_stock_new + P.order_qty / 2) * P.std_cost_PKR).sum()
pouches_per_day = 1 / P.set_index("material_id").gross_factor_per_pouch * P.set_index("material_id").avg_daily_usage
pouches_per_day = float(pouches_per_day.median()) * (1 + demand_up / 100)

# ---------------------------------------------------------------- procurement facts at cut-off
open_ = F[F.line_status != "closed"].copy()
open_["days_overdue"] = (CUT - open_.promised_date).dt.days
stale = open_[open_.days_overdue > 90]
recent_late = open_[(open_.days_overdue > 0) & (open_.days_overdue <= 90)]
not_due = open_[open_.days_overdue <= 0]
otif = k("OTIF")
off_contract = k("Off-contract (maverick) spend")
top5 = k("Top-5 supplier spend share")

# ---------------------------------------------------------------- alerts (business rules)
alerts = []
if len(stale):
    alerts.append(("High", "Procurement", f"{len(stale)} open PO lines are >90 days past promise ({pkr(stale.committed_spend_PKR.sum())})",
                   "Clean up: cancel or re-confirm; open-commitment figure is overstated", f"{pkr(stale.committed_spend_PKR.sum())} commitment to verify"))
low = P[P.below_ROP]
if len(low):
    crit = ", ".join(low.material_id.head(6))
    alerts.append(("High" if (low.days_cover < L[low.index]).any() else "Medium", "Inventory",
                   f"{len(low)} materials at/below reorder point ({crit})", "Release replenishment POs now (see Inventory view)",
                   pkr((low.order_now_qty * low.std_cost_PKR).sum()) + " to order"))
thin = P[P.closing_qty < P.safety_stock_new]
if len(thin):
    alerts.append(("High", "Inventory", f"Physical stock below safety stock: {', '.join(thin.material_id)}",
                   "Expedite open PO / confirm ASN today", "Production stop risk"))
if otif < 90:
    alerts.append(("Medium", "Procurement", f"Supplier OTIF {otif:.1f}% vs 90% rule", "Supplier reviews for bottom-5 scorecard suppliers", "—"))
if top5 > 50:
    alerts.append(("Medium", "Procurement / CPO", f"Top-5 suppliers hold {top5:.1f}% of spend; gelatin top supplier share 73%",
                   "Qualify a second gelatin source (Kraljic: Strategic)", "Continuity of A-class material"))
if off_contract > 5:
    alerts.append(("Medium", "Procurement", f"Off-contract spend PKR {off_contract:.2f}m (premium PKR {k('Off-contract price premium paid'):.2f}m)",
                   "Enforce contract releases; block non-contract POs > threshold", f"PKR {k('Off-contract price premium paid'):.2f}m avoidable"))
infeasible = SCEN[(SCEN.scenario_id == "S4") & (SCEN.status == "Infeasible")]
if len(infeasible):
    alerts.append(("Medium", "COO / Distribution", "Recommended 3-DC network has no feasible plan if one DC is lost",
                   "Keep a standby 3PL/4th-DC agreement before closing DCs", f"Saving PKR {NET['saving'] / 1e3:,.0f}k/yr at risk"))
if delay_mat != "(none)" and delay_days > 0:
    row = P[P.material_id == delay_mat].iloc[0]
    gap = max(0.0, delay_days - row.days_cover)
    alerts.insert(0, ("High" if gap > 0 else "Low", "Supply Planning",
                      f"{delay_mat} {row['name']} delayed {delay_days}d; stock covers {row.days_cover:.1f}d",
                      "Air-freight / alternate supplier / re-sequence production" if gap > 0 else "Absorbed by stock – monitor",
                      f"~{gap * pouches_per_day:,.0f} pouches at risk" if gap > 0 else "No production loss"))
ALERTS = pd.DataFrame(alerts[:7], columns=["Priority", "Owner", "What is happening", "Recommended action", "Impact"])

# ---------------------------------------------------------------- layout
HERO = f"""<div class="cm-stripe"><div style="background:{CHILLI_ORANGE}"></div><div style="background:{YELLOW}"></div>
<div style="background:{MAGENTA}"></div><div style="background:{BLUE}"></div><div style="background:{MILI}"></div><div style="background:{CHILLI}"></div></div>
<div class="cm-hero"><h1><span class="c">Chilli</span> <span class="m">Milli</span> · Supply Chain Control Tower</h1>
<p><span class="cm-chip" style="background:{YELLOW};color:{PLUM_DARK}">Ismail Industries Ltd</span>
<span class="cm-chip" style="background:{CHILLI};color:#fff">Candyland Chili Mili 18 g</span>
<span class="cm-chip" style="background:{MILI};color:#24400D">Data as at {CUT:%d %b %Y}</span></p>
<p>From raw material to retail shelf · {DISCLAIMER}</p></div>"""
if MASCOT:
    h_txt, h_img = st.columns([5, 1], vertical_alignment="center")
    h_txt.markdown(HERO, unsafe_allow_html=True)
    h_img.image(MASCOT, width="stretch")
    h_img.caption(MASCOT_CREDIT)
else:
    st.markdown(HERO, unsafe_allow_html=True)
if demand_up or lead_up or service != 0.98 or delay_days:
    st.warning(f"SCENARIO ACTIVE: demand {demand_up:+d}% · lead time +{lead_up}d · service {service:.0%}"
               + (f" · {delay_mat} delayed {delay_days}d" if delay_days and delay_mat != '(none)' else ""))

ceo, proc, inv, risk, net = st.tabs(["CEO / COO", "Procurement & Suppliers", "Inventory & Production", "Predictive Risk", "Network"])

with ceo:
    st.subheader("60-second view")
    c = st.columns(4)
    c[0].metric("Procurement spend (24 m, ex-tax)", pkr(k("Committed spend") * 1e6))
    c[1].metric("Supplier OTIF", f"{otif:.1f}%", f"{otif - 95:.1f} pp vs 95% target")
    c[2].metric("Forecast accuracy (100 − WAPE)", f"{100 - FORECAST_WAPE:.1f}%")
    fg_fill = FG.shipped_pouches.sum() / FG.demand_pouches.sum()
    c[3].metric("Customer fill rate (FG)", f"{fg_fill:.1%}")
    c = st.columns(4)
    c[0].metric("Safety + cycle stock value", pkr(new_inv), f"{(new_inv / base_inv - 1) * 100:+.1f}% vs base", delta_color="inverse")
    c[1].metric("Materials below reorder point", int(P.below_ROP.sum()))
    c[2].metric("Stale open POs (>90 d late)", len(stale))
    c[3].metric("Network saving (MILP)", f"PKR {NET['saving'] / 1e3:,.0f}k/yr", f"{NET['saving_pct']:.1%}")
    st.subheader("Priority alerts and actions")
    st.dataframe(ALERTS, hide_index=True, width="stretch")
    st.subheader("Why: production lost to material stockouts (diagnostic)")
    lost = SO.dropna(subset=["lost_production_pouches"]).groupby("material_id").lost_production_pouches.sum().sort_values(ascending=False).head(8).reset_index()
    lost = lost.merge(POL[["material_id", "name"]], on="material_id", how="left")
    lost["material"] = lost.material_id + " " + lost.name.fillna("")
    lost["k_pouches"] = lost.lost_production_pouches / 1000
    st.altair_chart(bar(lost, "k_pouches", "material", CHILLI, "Thousand pouches of production lost (3 yrs)"), width="stretch", theme=None)
    st.caption("Customer fill rate stays high because finished-goods stock absorbs the shortfalls; the cost shows up as lost production days.")

with proc:
    c = st.columns(4)
    c[0].metric("Median PR → PO", f"{k('Median PR to PO issue'):.0f} days")
    c[1].metric("On-time delivery", f"{k('On-time delivery'):.1f}%")
    c[2].metric("PPV vs standard", f"PKR {k('PPV vs BOM v1.0 standard'):.2f}m", f"{k('PPV % of standard'):.1f}%", delta_color="inverse")
    c[3].metric("3-way match exceptions", f"{k('3-way match exception rate'):.1f}%")
    left, right = st.columns(2)
    sp = F.groupby("category").committed_spend_PKR.sum().sort_values(ascending=False).head(10).reset_index()
    left.markdown("**Spend by supplier category (PKR)**")
    left.altair_chart(bar(sp.assign(spend_PKR_m=sp.committed_spend_PKR / 1e6), "spend_PKR_m", "category", PLUM, "PKR million"), width="stretch", theme=None)
    right.markdown("**Supplier risk ranking (lowest score first)**")
    right.dataframe(SCORE.sort_values("score_0_100")[["supplier_name", "category", "spend_PKR", "otif_pct", "quality_accept_pct", "score_0_100", "grade"]]
                    .head(10).round(1), hide_index=True, width="stretch")
    st.markdown("**Open PO lines by age vs promised date**")
    bins = pd.cut(open_.days_overdue, [-999, 0, 30, 90, 365, 9999], labels=["not yet due", "1–30 d late", "31–90 d late", "91–365 d late", ">1 yr late"])
    st.dataframe(open_.groupby(bins, observed=False).agg(lines=("po_line_id", "count"), value_PKR=("committed_spend_PKR", "sum")).round(0), width="stretch")
    st.markdown("**Kraljic segmentation and recommended sourcing strategy**")
    st.dataframe(SEG[["material_id", "name", "spend_share_pct", "supply_risk_0_100", "kraljic_segment", "recommended_strategy"]].round(1), hide_index=True, width="stretch")

with inv:
    st.markdown(f"Policy recalculated live: z = {Z:.2f} · SS = z·√(L·σd² + d²·σL²) · ROP = d·L + SS")
    show = P[["material_id", "name", "uom", "closing_qty", "on_order_qty", "daily_use_new", "days_cover", "safety_stock_new", "ROP_new", "below_ROP", "order_now_qty"]].copy()
    show.columns = ["Material", "Name", "UoM", "On hand", "On order", "Daily use", "Days of cover", "Safety stock", "Reorder point", "Order now?", "Suggested qty"]
    st.dataframe(show.sort_values(["Order now?", "Days of cover"], ascending=[False, True]).round(1), hide_index=True, width="stretch")
    c = st.columns(3)
    c[0].metric("Base inventory (SS + Q/2)", pkr(base_inv))
    c[1].metric("Scenario inventory", pkr(new_inv), f"{(new_inv / base_inv - 1) * 100:+.1f}%", delta_color="inverse")
    c[2].metric("Production plan attainment (3 yrs)", f"{PROD.completed_pouches.sum() / PROD.planned_pouches.sum():.1%}")
    st.caption("10% inventory cut challenge: lower the service level slider and watch the inventory change and the extra materials flagged. "
               "Recommendation: cut only C-class / low-risk items, not gelatin, glucose or film.")

with risk:
    st.subheader("PO delay prediction – honest status")
    st.info("Leakage-safe logistic regression (time-based split, features known at PO issue): test ROC-AUC 0.53. "
            "That is barely better than chance, because delays in the synthetic data are largely random. "
            "We therefore do NOT rely on the model; the register below is prioritised by business rules (days overdue × material criticality), "
            "and the model score is shown only as supporting information.")
    if REG is not None:
        R = REG.copy()
        R["days_overdue"] = (CUT - R.promised_date).dt.days
        R["rule_priority"] = np.select([(R.days_overdue > 90), (R.days_overdue > 0) & (R.criticality_class == "A"), (R.days_overdue > 0)],
                                       ["1 Clean-up (stale)", "2 Expedite (A-class late)", "3 Chase (late)"], "4 Monitor (not due)")
        st.markdown("**Five POs needing immediate attention** (recently late, highest criticality and value)")
        top = R[(R.days_overdue > 0) & (R.days_overdue <= 90)].sort_values(["criticality_class", "line_value_PKR"], ascending=[True, False]).head(5)
        st.dataframe(top[["po_line_id", "supplier_id", "material_id", "criticality_class", "line_value_PKR", "promised_date", "days_overdue", "risk"]],
                     hide_index=True, width="stretch")
        st.markdown("**Full prioritised risk register**")
        st.dataframe(R.sort_values(["rule_priority", "line_value_PKR"], ascending=[True, False])[
            ["rule_priority", "po_line_id", "supplier_id", "material_id", "criticality_class", "line_value_PKR", "days_overdue", "risk", "band"]],
            hide_index=True, width="stretch")
    else:
        st.error("Run 05- Capstone/ml/01_PO_Delay_Baseline.ipynb first to create po_risk_register.csv")

with net:
    c = st.columns(4)
    c[0].metric("Recommended DCs", NET["rec_dcs"])
    c[1].metric("Annual saving", f"PKR {NET['saving'] / 1e3:,.0f}k", f"{NET['saving_pct']:.1%}")
    c[2].metric("Cost per pouch", f"PKR {NET['cpu_r']:.2f}", f"{NET['cpu_r'] - NET['cpu_b']:+.2f}", delta_color="inverse")
    c[3].metric("Saving range (sensitivity)", f"{NET['sens_min'] / 1e3:,.0f}–{NET['sens_max'] / 1e3:,.0f}k")
    st.markdown("**Stress tests from the MILP (M3)**")
    st.dataframe(SCEN[["scenario", "plan", "status", "open_dcs", "fill_rate", "cost_per_unit_served", "saving_vs_scenario_baseline_annual", "note"]].round(3),
                 hide_index=True, width="stretch")
    st.caption("This is the only optimisation in the Control Tower (PuLP MILP). Demand +20% exceeds plant capacity: fill rate falls to ~84% in every design.")
