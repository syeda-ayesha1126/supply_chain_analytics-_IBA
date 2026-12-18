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
PLUM, PLUM_DARK, CHILLI, CHILLI_ORANGE, MILI = "#92236C", "#341539", "#C42222", "#FF8F29", "#7EC143"
MAGENTA, YELLOW, BLUE, CREAM = "#E30D7D", "#F6D804", "#3D56A5", "#FBF4F8"
FLAME, MAROON, GOLD = CHILLI_ORANGE, PLUM_DARK, YELLOW            # aliases used by the charts below
def bar(df, x, y, color, x_title):
    """Horizontal bar chart in the Chilli Milli style: white card, readable labels, value tooltip."""
    return (alt.Chart(df).mark_bar(color=color, cornerRadiusEnd=4, height=22)
            .encode(x=alt.X(x, title=x_title, axis=alt.Axis(format=",.0f")),
                    y=alt.Y(y, sort="-x", title=None),
                    tooltip=[alt.Tooltip(y), alt.Tooltip(x, format=",.0f")])
            .properties(height=max(220, 34 * len(df)), background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
            .configure_axis(labelColor="#3D0C30", titleColor="#341539", labelFontSize=13, titleFontSize=13,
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
  .cm-hero {{ background: {PLUM_DARK}; border-radius: 0 0 18px 18px; padding: 20px 28px; margin-bottom: 14px; }}
  .cm-hero h1 {{ color: #FFFFFF; margin: 0; font-size: 2.1rem; font-weight: 800; }}
  .cm-hero .c {{ color: {CHILLI_ORANGE}; }} .cm-hero .m {{ color: {MILI}; }}
  .cm-hero p  {{ color: #F7E3EF; margin: 4px 0 0 0; font-size: .95rem; }}
  .cm-chip {{ display:inline-block; border-radius: 999px; padding: 2px 12px; font-weight: 700; font-size: .8rem; margin-right: 6px; }}
  [data-testid="stMetric"] {{ background: #FFFFFF; border-top: 5px solid {PLUM}; border-radius: 0; padding: 12px 14px; }}
  [data-testid="stMetricLabel"] p {{ color: {PLUM_DARK} !important; font-weight: 600; }}
  [data-testid="stMetricValue"] {{ color: {PLUM}; font-weight: 800; }}
  .stTabs [role="tab"] {{ background: #F3DDEA; border-radius: 10px 10px 0 0; padding: 8px 16px; color: {PLUM_DARK}; font-weight: 600; }}
  .stTabs [role="tab"][aria-selected="true"] p {{ color: #FFFFFF !important; }}
  .stTabs [role="tab"][aria-selected="true"] {{ background: {PLUM_DARK} !important; color: #FFFFFF !important; }}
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

# ---------------------------------------------------------------- extra styling for cards
GREEN_T, RED_T, AMBER_T = "#2F6B0E", "#A51C1C", "#8A6A00"
RAG = {"red": (CHILLI, "Act now"), "amber": ("#E3A600", "Watch"), "green": (MILI, "On track"), "grey": ("#9C8A96", "Info")}
st.markdown(f"""<style>
 .kpi {{ background:#fff; border-radius:12px; padding:14px 16px; border:1px solid #EFDDE8; height:100%; }}
 .kpi .lab {{ color:{PLUM_DARK}; font-weight:600; font-size:.88rem; }}
 .kpi .val {{ color:#3D0C30; font-weight:800; font-size:1.9rem; line-height:1.15; margin:4px 0; }}
 .kpi .tgt {{ color:#6B5563; font-size:.8rem; }}
 .dot {{ display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:6px; }}
 .pill {{ display:inline-block; border-radius:999px; padding:1px 9px; font-size:.72rem; font-weight:700; color:#fff; float:right; }}
 .q {{ display:flex; align-items:center; gap:10px; margin:12px 0 6px; }}
 .kc {{ background:#fff; border-radius:10px; padding:10px 10px 9px; text-align:center; border:1px solid #EFDDE8; border-top:5px solid; }}
 .kc .lab {{ color:{PLUM_DARK}; font-weight:600; font-size:.8rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
 .kc .val {{ color:#3D0C30; font-weight:900; font-size:2.25rem; line-height:1.1; margin:4px 0 2px; }}
 .kc .tgt {{ color:#6B5563; font-size:.72rem; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }}
 .strip {{ background:#fff; border:1px solid #EFDDE8; border-radius:10px; padding:8px 14px; font-size:.84rem; color:#3D0C30; display:flex; gap:16px; flex-wrap:nowrap; white-space:nowrap; overflow:hidden; align-items:center; }}
 .strip b {{ color:{PLUM_DARK}; }}
 .q .n {{ background:{PLUM_DARK}; color:#fff; border-radius:8px; padding:2px 10px; font-weight:800; }}
 .q .t {{ color:{PLUM_DARK}; font-weight:800; font-size:1.25rem; }}
 .q .s {{ color:#6B5563; font-size:.9rem; }}
 .alert {{ background:#fff; border-radius:12px; padding:12px 14px; border:1px solid #EFDDE8; border-left:7px solid; margin-bottom:10px; }}
 .alert .h {{ font-weight:700; color:#3D0C30; }} .alert .a {{ color:#3D0C30; margin-top:4px; }}
 .alert .m {{ color:#6B5563; font-size:.8rem; margin-top:6px; }}
 .delta {{ background:#fff; border-radius:12px; padding:10px 12px; border:2px dashed {PLUM}; }}
 .delta .lab {{ color:{PLUM_DARK}; font-size:.8rem; font-weight:600; }}
 .delta .v {{ color:#3D0C30; font-size:1.05rem; font-weight:700; }}
 [data-testid="stSidebar"] .stButton button {{ background:#FFFFFF; border:0; }}
 [data-testid="stSidebar"] .stButton button p {{ color:{PLUM_DARK} !important; font-weight:700; }}
 [data-testid="stSidebar"] .stButton button:hover {{ background:{YELLOW}; }}
 [data-testid="stMainBlockContainer"], .block-container {{ padding-top: 1.2rem !important; }}
 [data-testid="stHeader"] {{ height: 2.4rem; background: transparent; }}
 [data-testid="stSidebarHeader"] {{ height: 2rem; padding: .4rem 1rem 0; }}
 [data-testid="stSidebarUserContent"] {{ padding-top: 0 !important; }}
 [data-testid="stSidebar"] h1 {{ padding-top: 0; font-size: 1.5rem; }}
 .cm-hero {{ padding: 16px 26px !important; }} .cm-hero h1 {{ font-size: 1.9rem !important; }}
 .mascot-credit {{ font-size: .68rem; color: #7A6271; line-height: 1.25; margin-top: -6px; }}
 [data-testid="stMain"] [data-testid="stCheckbox"] label > span + div {{ background-color:#FFFFFF !important; border:2px solid {PLUM_DARK} !important; }}
 [data-testid="stMain"] [data-testid="stCheckbox"] label:has(input:checked) > span + div {{ background-color:{CHILLI} !important; border-color:{CHILLI} !important; }}
 .up {{ color:{RED_T}; }} .down {{ color:{GREEN_T}; }}
</style>""", unsafe_allow_html=True)


def kpi(col, label, value, target, rag):
    c, word = RAG[rag]
    col.markdown(f"""<div class="kpi"><div class="lab"><span class="dot" style="background:{c}"></span>{label}
    <span class="pill" style="background:{c}">{word}</span></div><div class="val">{value}</div>
    <div class="tgt">{target}</div></div>""", unsafe_allow_html=True)


def kpic(col, label, value, target, rag):
    c, word = RAG[rag]
    col.markdown(f"""<div class="kc" style="border-top-color:{c}" title="{word}"><div class="lab"><span class="dot" style="background:{c}"></span>{label}</div>
    <div class="val" style="{'font-size:1.45rem;white-space:nowrap' if len(str(value)) > 9 else ''}">{value}</div><div class="tgt">{target}</div></div>""", unsafe_allow_html=True)


def question(n, title, sub):
    st.markdown(f'<div class="q"><span class="n">{n}</span><span class="t">{title}</span><span class="s">{sub}</span></div>',
                unsafe_allow_html=True)


def alert_card(col, prio, owner, what, action, impact):
    c = {"High": CHILLI, "Medium": "#E3A600", "Low": MILI}[prio]
    col.markdown(f"""<div class="alert" style="border-left-color:{c}"><div class="h">
    <span class="pill" style="background:{c};float:none;margin-right:6px">{prio}</span>{what}</div>
    <div class="a">&#10140; {action}</div><div class="m">Owner: {owner} &nbsp;·&nbsp; Impact: {impact}</div></div>""",
                 unsafe_allow_html=True)


def table(df, **fmt):
    """Dataframe with friendly number formats: fmt maps column -> format string."""
    cfg = {c: st.column_config.NumberColumn(c, format=f) for c, f in fmt.items()}
    return st.dataframe(df, hide_index=True, width="stretch", column_config=cfg)


# ---------------------------------------------------------------- scenario presets (the five guideline scenarios)
DEFAULTS = {"dem": 0, "lead": 0, "svc": 0.98, "svc_bc": 0.98, "q_bc": 0, "dmat": "(none)", "ddays": 0, "focus5": False}
for key, v in DEFAULTS.items():
    st.session_state.setdefault(key, v)
PRESETS = {
    "1 · Demand +20%": {"dem": 20},
    "2 · Lead time +7 days": {"lead": 7},
    "3 · Five POs need attention": {"focus5": True},
    "4 · Inventory −10%": {"svc_bc": 0.90, "q_bc": -30},
    "5 · Gelatin delayed 30 days": {"dmat": "RM-003", "ddays": 30},
}


def apply(name):
    for key, v in DEFAULTS.items():
        st.session_state[key] = v
    for key, v in PRESETS.get(name, {}).items():
        st.session_state[key] = v
    st.session_state["active"] = name


st.sidebar.title("Executive Decision Challenge")
st.sidebar.caption("Pick a guideline scenario, or move the levers yourself.")
for name in PRESETS:
    st.sidebar.button(name, on_click=apply, args=(name,), width="stretch")
st.sidebar.button("↺ Reset to base case", on_click=apply, args=("",), width="stretch")
st.sidebar.divider()
st.sidebar.slider("Demand change %", -20, 40, step=5, key="dem")
st.sidebar.slider("Supplier lead time + days", 0, 21, step=1, key="lead")
st.sidebar.select_slider("Service level, A-class materials", [0.90, 0.95, 0.98, 0.99], key="svc")
st.sidebar.select_slider("Service level, B/C-class materials", [0.90, 0.95, 0.98, 0.99], key="svc_bc")
st.sidebar.slider("Order size change, B/C materials %", -50, 0, step=10, key="q_bc")
st.sidebar.selectbox("Critical material delayed", ["(none)"] + sorted(POL[POL.procured == "Y"].material_id), key="dmat")
st.sidebar.slider("Delay of that material (days)", 0, 30, step=1, key="ddays")
st.sidebar.divider()
st.sidebar.caption(DISCLAIMER)
if MASCOT:
    st.sidebar.caption(MASCOT_CREDIT)
S = st.session_state
ZMAP = {0.90: 1.2816, 0.95: 1.6449, 0.98: 2.0537, 0.99: 2.3263}

# ---------------------------------------------------------------- inventory engine (one function -> base case and scenario)
mm_crit = pd.read_csv(os.path.join(M4, "data", "materials_machines.csv"))[["material_id", "criticality_class"]]
last = MI[MI.date == MI.date.max()][["material_id", "closing_qty", "on_order_qty", "std_cost_PKR"]]
BASE_P = POL[(POL.procured == "Y") & (POL.type != "MRO")].merge(last, on="material_id").merge(mm_crit, on="material_id", how="left")
BASE_P["criticality_class"] = BASE_P.criticality_class.fillna("C")


def engine(dem=0, lead=0, svc=0.98, svc_bc=0.98, q_bc=0, dmat="(none)", ddays=0):
    P = BASE_P.copy()
    is_a = P.criticality_class == "A"
    z = np.where(is_a, ZMAP[svc], ZMAP[svc_bc])
    P["d"] = P.avg_daily_usage * (1 + dem / 100)
    sd = P.sd_daily_usage * (1 + dem / 100)
    P["L"] = P.lead_mean_days + lead
    P["SS"] = z * np.sqrt(P.L * sd ** 2 + P.d ** 2 * P.lead_sd_days ** 2)
    P["ROP"] = P.d * P.L + P.SS
    P["Q"] = np.where(is_a, P.order_qty, P.order_qty * (1 + q_bc / 100))
    P["position"] = P.closing_qty + P.on_order_qty
    P["days_cover"] = P.closing_qty / P.d
    P["status"] = np.select(
        [(P.closing_qty < P.SS) & (P.on_order_qty > 0), P.position < P.ROP, P.closing_qty < P.ROP],
        ["Expedite incoming PO", "Order now", "Watch"], "OK")
    P["order_qty_now"] = np.where(P.status == "Order now", np.maximum(P.Q, P.ROP - P.position + P.Q), 0)
    P["inv_value"] = (P.SS + P.Q / 2) * P.std_cost_PKR
    pouches_day = float((P.avg_daily_usage / P.gross_factor_per_pouch).median()) * (1 + dem / 100)
    lost = 0.0
    if dmat != "(none)" and ddays > 0:
        r = P[P.material_id == dmat]
        if len(r):
            lost = max(0.0, ddays - float(r.days_cover.iloc[0])) * pouches_day
    m = {"inv": P.inv_value.sum(), "action": int((P.status.isin(["Expedite incoming PO", "Order now"])).sum()),
         "cash": float((P.order_qty_now * P.std_cost_PKR).sum()), "lost": lost,
         "gel_cover": float(P.loc[P.material_id == "RM-003", "days_cover"].iloc[0])}
    return P, m


BASE, MB = engine()
P, MS = engine(S.dem, S.lead, S.svc, S.svc_bc, S.q_bc, S.dmat, S.ddays)
scenario_on = any(S[k_] != v for k_, v in DEFAULTS.items())

# ---------------------------------------------------------------- facts used across views
open_ = F[F.line_status != "closed"].copy()
open_["days_overdue"] = (CUT - open_.promised_date).dt.days
stale = open_[open_.days_overdue > 90]
otif = k("OTIF")
off_contract = k("Off-contract (maverick) spend")
top5 = k("Top-5 supplier spend share")
fg_fill = FG.shipped_pouches.sum() / FG.demand_pouches.sum()
attain = PROD.completed_pouches.sum() / PROD.planned_pouches.sum()
net_fill = SCEN.loc[(SCEN.scenario_id == "S2") & (SCEN.status == "Optimal"), "fill_rate"].min()

if REG is not None:
    R = REG.copy()
    R["days_overdue"] = (CUT - R.promised_date).dt.days
    R["Priority"] = np.select([R.days_overdue > 90, (R.days_overdue > 0) & (R.criticality_class == "A"), R.days_overdue > 0],
                              ["1 Clean up (stale)", "2 Expedite (A-class, late)", "3 Chase (late)"], "4 Monitor (not due)")
    TOP5 = (R[(R.days_overdue > 0) & (R.days_overdue <= 90)]
            .sort_values(["criticality_class", "line_value_PKR"], ascending=[True, False]).head(5))
else:
    R = TOP5 = None

# ---------------------------------------------------------------- alerts (business rules, max 7)
alerts = []
if S.dmat != "(none)" and S.ddays > 0:
    r = P[P.material_id == S.dmat].iloc[0]
    alerts.append(("High" if MS["lost"] > 0 else "Low", "Supply Planning",
                   f"{r['name']} ({S.dmat}) delayed {S.ddays} days; stock covers {r.days_cover:.0f} days",
                   "Air-freight the open PO, call the second supplier, re-sequence production" if MS["lost"] > 0 else "Absorbed by stock; monitor daily",
                   f"~{MS['lost']:,.0f} pouches of production at risk" if MS["lost"] > 0 else "No production loss"))
exp = P[P.status == "Expedite incoming PO"]
if len(exp):
    alerts.append(("High", "Procurement", f"Stock below safety level with a PO in transit: {', '.join(exp.name)}",
                   "Confirm dispatch / ASN with the supplier today and expedite", "Line-stop risk on an A-class material"))
orders = P[P.status == "Order now"]
if len(orders):
    alerts.append(("High", "Inventory", f"{len(orders)} materials below reorder point: {', '.join(orders.name.head(4))}",
                   "Release replenishment POs (Inventory view lists quantities)", f"PKR {MS['cash'] / 1e6:,.2f}m to order"))
if len(stale):
    alerts.append(("High", "Procurement", f"{len(stale)} open PO lines are more than 90 days past their promised date",
                   "Cancel or re-confirm each line; open commitments are overstated", f"PKR {stale.committed_spend_PKR.sum() / 1e6:,.2f}m to verify"))
if S.focus5 and TOP5 is not None:
    alerts.append(("High", "Procurement", "Five recently late PO lines on A-class materials",
                   "Call each supplier today (list in Predictive Risk view)", f"PKR {TOP5.line_value_PKR.sum() / 1e3:,.0f}k of material"))
if top5 > 50:
    alerts.append(("Medium", "CPO", f"Gelatin: top supplier holds 73% of category spend; top 5 suppliers hold {top5:.0f}% overall",
                   "Qualify a second gelatin supplier (Kraljic: strategic)", "Continuity of the main gelling agent"))
if otif < 90:
    alerts.append(("Medium", "Procurement", f"Supplier OTIF {otif:.1f}% against a 95% target",
                   "Quarterly reviews with the five lowest-scoring suppliers", "Fewer late receipts and lost production days"))
if off_contract > 5:
    alerts.append(("Medium", "Procurement", f"Off-contract spend PKR {off_contract:.2f}m",
                   "Route purchases through contracts; block non-contract POs above a threshold",
                   f"PKR {k('Off-contract price premium paid'):.2f}m premium avoidable"))
if (SCEN.scenario_id.eq("S4") & SCEN.status.eq("Infeasible")).any():
    alerts.append(("Medium", "COO", "Recommended 3-DC network has no feasible plan if one DC is lost",
                   "Sign a standby 3PL / 4th-DC agreement before closing DCs", f"PKR {NET['saving'] / 1e3:,.0f}k/yr saving at risk"))
order = {"High": 0, "Medium": 1, "Low": 2}
ALERTS = sorted(alerts, key=lambda a: order[a[0]])[:7]

# ---------------------------------------------------------------- ESG outputs (04- Risk-ESG)
ESG_DIR = os.path.join(ROOT, "04- Risk-ESG")
ESG = pd.read_csv(os.path.join(ESG_DIR, "esg_indicators.csv"))
ESG_NET = pd.read_csv(os.path.join(ESG_DIR, "network_co2_by_design.csv"))
ESG_NET["key"] = ESG_NET.model.str.split(":").str[0].str.split(" ").str[0]
ESG_NET = ESG_NET.set_index("key").rename(columns={"vs_baseline_%": "vs"})

INTEG = os.path.join(ROOT, "05- Capstone", "integration")
FC = pd.read_csv(os.path.join(INTEG, "forecast_weekly.csv"), parse_dates=["Week_Start_Date"])
REQ = pd.read_csv(os.path.join(INTEG, "material_requirements_next12w.csv"))
REAL = pd.read_csv(os.path.join(ROOT, "Data", "Real Data", "IIL_Annual_Report_2025_facts.csv")).set_index("fact")
rv = lambda f: REAL.loc[f, "value"]

# ---------------------------------------------------------------- header
HERO = f"""<div class="cm-stripe"><div style="background:{CHILLI_ORANGE}"></div><div style="background:{YELLOW}"></div>
<div style="background:{MAGENTA}"></div><div style="background:{BLUE}"></div><div style="background:{MILI}"></div><div style="background:{CHILLI}"></div></div>
<div class="cm-hero"><h1><span class="c">Chilli</span> <span class="m">Milli</span> · Supply Chain Control Tower</h1>
<p><span class="cm-chip" style="background:{YELLOW};color:{PLUM_DARK}">Ismail Industries Ltd</span>
<span class="cm-chip" style="background:{CHILLI};color:#fff">Candyland Chili Mili 18 g</span>
<span class="cm-chip" style="background:{MILI};color:#24400D">Data as at {CUT:%d %b %Y}</span></p>
<p>From raw material to retail shelf · {DISCLAIMER}</p></div>"""
if MASCOT:
    h_txt, h_img = st.columns([7, 1], vertical_alignment="center")
    h_txt.markdown(HERO, unsafe_allow_html=True)
    h_img.image(MASCOT, width="stretch")
    h_img.markdown(f'<div class="mascot-credit">© Candyland / Ismail Industries Ltd</div>', unsafe_allow_html=True)
else:
    st.markdown(HERO, unsafe_allow_html=True)


def delta_box(col, label, before, after, fmt, worse_if_up=True, suffix=""):
    diff = after - before
    cls = "" if abs(diff) < 1e-9 else ("up" if (diff > 0) == worse_if_up else "down")
    arrow = "" if not cls else ("▲" if diff > 0 else "▼")
    col.markdown(f'<div class="delta"><div class="lab">{label}</div><div class="v">{fmt(before)} → '
                 f'<span class="{cls}">{fmt(after)} {arrow}</span>{suffix}</div></div>', unsafe_allow_html=True)


if scenario_on:
    name = S.get("active") or "Custom scenario"
    st.markdown(f"#### Scenario running: {name}")
    c = st.columns(5)
    delta_box(c[0], "Inventory value (PKR)", MB["inv"], MS["inv"], lambda v: f"{v / 1e6:,.2f}m",
              suffix=f" ({(MS['inv'] / MB['inv'] - 1) * 100:+.1f}%)")
    delta_box(c[1], "Materials needing action", MB["action"], MS["action"], lambda v: f"{v:.0f}")
    delta_box(c[2], "Cash to order now (PKR)", MB["cash"], MS["cash"], lambda v: f"{v / 1e6:,.2f}m")
    delta_box(c[3], "Production at risk (pouches)", MB["lost"], MS["lost"], lambda v: f"{v:,.0f}")
    if S.dem >= 20:
        delta_box(c[4], "Network fill rate (MILP)", 0.970, net_fill, lambda v: f"{v:.1%}", worse_if_up=False)
    else:
        delta_box(c[4], "Gelatin days of cover", MB["gel_cover"], MS["gel_cover"], lambda v: f"{v:.1f}", worse_if_up=False)

P2P_YEARS = 2.0                                         # procure-to-pay data covers Jul 2024 – Jun 2026
cost_pouch = float(FG.std_cost_per_pouch.iloc[-1])
margin_pouch = cost_pouch / (1 - 0.2076) * 0.2076       # IIL gross margin 20.76% (REAL, Annual Report 2025 p.189)
inv_release = max(0.0, MB["inv"] - MS["inv"])
VALUE = [
    # key, action, PKR, type, evidence, owner
    ("v_net", "Redesign network to 3 DCs (with a standby 3PL)", NET["saving"], "Saving / year",
     f"MILP result; sensitivity range PKR {NET['sens_min'] / 1e3:,.0f}–{NET['sens_max'] / 1e3:,.0f}k", "COO"),
    ("v_leak", "Make suppliers invoice at the negotiated price", k("Savings leakage") * 1e6 / P2P_YEARS, "Saving / year",
     f"PKR {k('Savings leakage'):.2f}m leaked over 2 yrs (incl. PKR {k('Volume discount not applied on invoice'):.2f}m volume discounts not applied)", "Procurement"),
    ("v_contract", "Stop off-contract buying", k("Off-contract price premium paid") * 1e6 / P2P_YEARS, "Saving / year",
     f"PKR {k('Off-contract price premium paid'):.2f}m premium over 2 yrs", "Procurement"),
    ("v_epd", "Pay on time to capture 2/10 early-payment discounts", k("Early-payment discount leakage") * 1e6 / P2P_YEARS, "Saving / year",
     f"PKR {k('Early-payment discount leakage'):.3f}m missed over 2 yrs", "Finance"),
    ("v_recover", "Recover open volume-discount claims from suppliers", k("of which still unrecovered (open)") * 1e6, "One-off cash",
     "Open 3-way-match exceptions", "Finance"),
    ("v_stale", "Clean up 209 stale open POs", stale.committed_spend_PKR.sum(), "Commitment to verify",
     "Overstated open commitments; not a profit, frees budget and planning accuracy", "Procurement"),
]
if inv_release > 0:
    VALUE.append(("v_inv", f"Adopt the inventory policy in '{S.get('active') or 'this scenario'}'", inv_release, "One-off cash",
                  "Working capital released vs base policy", "Inventory"))
if MS["lost"] > 0:
    VALUE.append(("v_risk", f"Act on the {S.dmat} delay alert now", MS["lost"] * margin_pouch, "Risk avoided",
                  f"{MS['lost']:,.0f} pouches × PKR {margin_pouch:.2f} gross margin per pouch", "Supply Planning"))

ceo, proc, inv, risk = st.tabs(["CEO / Executive", "Procurement & Supplier", "Inventory & User Department", "Predictive Risk & ESG"])

# ================================================================ CEO / COO
with ceo:
    question("1", "What is happening?", "descriptive · six KPIs against target")
    c = st.columns(6, gap="small")
    kpic(c[0], "Customer fill rate", f"{fg_fill:.1%}", "Target ≥ 98%", "green" if fg_fill >= .98 else "red")
    kpic(c[1], "Supplier OTIF", f"{otif:.1f}%", "Target ≥ 95%", "red" if otif < 90 else "amber" if otif < 95 else "green")
    kpic(c[2], "Forecast accuracy", f"{100 - FORECAST_WAPE:.1f}%", "Target ≥ 90% · 100 − WAPE", "green")
    kpic(c[3], "Plan attainment", f"{attain:.1%}", "Target ≥ 95% · 3 yrs", "red" if attain < .9 else "amber")
    kpic(c[4], "Materials to act on", f"{MS['action']}", "Target 0", "red" if MS["action"] else "green")
    kpic(c[5], "Stale POs > 90 days", f"{len(stale)}", f"Target 0 · PKR {stale.committed_spend_PKR.sum() / 1e6:,.2f}m", "red" if len(stale) else "green")
    st.markdown(f"""<div style="font-size:.75rem;color:#6B5563;margin:4px 0 8px">Top bar: <span style="color:{MILI}">■</span> on track ·
    <span style="color:#E3A600">■</span> watch · <span style="color:{CHILLI}">■</span> act now</div>
    <div class="strip"><span><b>Company context</b> <span class="pill" style="background:#3D56A5;float:none">REAL · Annual Report 2025</span></span> <span>Net sales <b>PKR {float(rv('Net sales FY2025')) / 1000:,.1f}bn</b> (−3.4%)</span> <span>Inventory turnover <b>{float(rv('Inventory turnover FY2025')):.2f}×</b></span> <span>Days in inventory <b>{float(rv('Days in inventory FY2025')):.0f}</b> (FY24: 64)</span> <span>Avg inventory <b>PKR {float(rv('Average inventory FY2025')) / 1000:,.1f}bn</b></span></div>""", unsafe_allow_html=True)

    sav_av = sum(v for _, _, v, t_, _, _ in VALUE if t_ == "Saving / year")
    st.markdown(f"""<div style="background:{PLUM_DARK};color:#fff;border-radius:12px;padding:12px 18px;margin:10px 0 4px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px">
    <span style="font-size:1.05rem"><b>Bottom line:</b> 3 critical issues · {len(VALUE)} decisions ·
    <b style="color:{YELLOW};font-size:1.35rem">PKR {sav_av / 1e6:,.2f}m a year</b> in recurring savings available</span>
    <a href="#decisions" target="_self" style="background:{YELLOW};color:{PLUM_DARK};padding:6px 14px;border-radius:999px;font-weight:800;text-decoration:none">Approve decisions ↓</a></div>""", unsafe_allow_html=True)

    question("2", "Why is it happening?", "diagnostic · where production is lost")
    left, right = st.columns([3, 2])
    lost = (SO.dropna(subset=["lost_production_pouches"]).groupby("material_id").lost_production_pouches.sum()
            .sort_values(ascending=False).head(6).reset_index().merge(POL[["material_id", "name"]], on="material_id", how="left"))
    lost["material"] = lost.name.fillna(lost.material_id)
    lost["k_pouches"] = lost.lost_production_pouches / 1000
    left.altair_chart(bar(lost, "k_pouches", "material", CHILLI, "Thousand pouches of production lost (3 yrs)"), width="stretch", theme=None)
    right.markdown(f"""
- Customers stay served (**{fg_fill:.0%}** fill rate) because finished-goods stock absorbs the shocks.
- The cost is hidden in the factory: only **{attain:.0%}** of planned pouches were made.
- **Glucose syrup** shortages alone cost about **{lost.k_pouches.iloc[0]:,.0f}k pouches**, more than the next two materials combined.
- Root causes: supplier OTIF **{otif:.1f}%**, and **{len(stale)}** dead POs that make the open-order book look healthier than it is.
""")

    question("3", "What is likely to happen?", "predictive · 12-week forecast and the five guideline scenarios")
    left, right = st.columns([2, 3])
    fa = FC[FC.Type == "Actual"].tail(26); ff = FC[FC.Type == "Future"].copy()
    wk_f = float(ff.Forecast.iloc[0]) * (1 + S.dem / 100); ff = ff.assign(F=wk_f, lo=wk_f * .8, hi=wk_f * 1.2)
    mini = (alt.Chart(ff).mark_area(color=YELLOW, opacity=.35).encode(x="Week_Start_Date:T", y="lo:Q", y2="hi:Q")
            + alt.Chart(fa).mark_line(color=PLUM, strokeWidth=2.5).encode(x=alt.X("Week_Start_Date:T", title=None, axis=alt.Axis(format="%b %y")),
                                                                         y=alt.Y("Actual_Demand:Q", title="Pouches / week"))
            + alt.Chart(ff).mark_line(color=CHILLI, strokeWidth=3).encode(x="Week_Start_Date:T", y="F:Q"))
    left.markdown(f"**Demand: next 12 weeks ≈ {wk_f * 12:,.0f} pouches** (±20% band)")
    left.altair_chart(mini.properties(height=210, background="#FFFFFF", padding={"left": 8, "right": 12, "top": 8, "bottom": 8})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA").configure_view(stroke=None),
                      width="stretch", theme=None)
    rows_ = []
    for nm, kw in [("Demand +20%", dict(dem=20)), ("Lead time +7 days", dict(lead=7)), ("Inventory −10%", dict(svc_bc=0.90, q_bc=-30)),
                   ("Gelatin delayed 30 days", dict(dmat="RM-003", ddays=30))]:
        _, m_ = engine(**kw)
        rows_.append([nm, m_["action"], m_["cash"] / 1e6, (m_["inv"] / MB["inv"] - 1) * 100, m_["lost"]])
    rows_.append(["Five POs need attention", MB["action"], 0.0, 0.0, 0.0])
    so = pd.DataFrame(rows_, columns=["If…", "Act on", "Order (PKR m)", "Inventory %", "At risk (pouches)"])
    with right:
        st.markdown(f"**If… then…** (base case: {MB['action']} material to act on, printed film almost empty)")
        table(so, **{"Order (PKR m)": "%.2f", "Inventory %": "%+.1f", "At risk (pouches)": "%,.0f"})
        st.caption("Click a scenario in the sidebar to run it live. PO delays could not be predicted (3 models, AUC 0.49–0.54), so these are scenario forecasts, not ML.")

    st.markdown('<div id="decisions"></div>', unsafe_allow_html=True)
    question("4", "What should management do?", f"prescriptive · tick the decisions you approve · totals update live")
    left, right = st.columns([3, 2])
    approved = []
    with left:
        for key, act, val, typ, ev, own in VALUE:
            if st.checkbox(f"**{act}** — PKR {val / 1e6:,.2f}m · {typ} · {own}", key=key, help=ev):
                approved.append((typ, val))
    tot = lambda rows, t: sum(v for ty, v in rows if ty == t)
    allrows = [(typ, val) for _, _, val, typ, _, _ in VALUE]
    with right:
        for typ, colr in [("Saving / year", MILI), ("One-off cash", BLUE), ("Risk avoided", CHILLI_ORANGE), ("Commitment to verify", "#9C8A96")]:
            if tot(allrows, typ) == 0:
                continue
            ap, av = tot(approved, typ), tot(allrows, typ)
            big = f"PKR {ap / 1e6:,.2f}m" if ap else f'<span style="color:#B9A3B2">PKR {av / 1e6:,.2f}m</span>'
            sub = f"approved · of PKR {av / 1e6:,.2f}m available" if ap else "available · tick to approve"
            st.markdown(f"""<div class="kc" style="margin-bottom:8px;border-top:0;border-left:7px solid {colr};text-align:left">
            <div class="lab">{typ}</div><div class="val" style="font-size:1.7rem">{big}</div><div class="tgt">{sub}</div></div>""", unsafe_allow_html=True)
        st.caption("Never added together: yearly savings, one-off cash, avoided risk and commitments are different kinds of value. Hover a decision for its evidence.")
    covered = ("past their promised", "Off-contract", "3-DC network", "delayed")
    ops = [a_ for a_ in ALERTS if not any(cv in a_[2] for cv in covered)]
    if ops:
        st.markdown(f"**Operational alerts** · {len(ops)} actions with no direct PKR saving")
        cols = st.columns(len(ops) if len(ops) <= 3 else 3)
        for i, a_ in enumerate(ops):
            alert_card(cols[i % len(cols)], *a_)

    question("5", "Distribution and sourcing decision", "the only optimised result · MILP (PuLP), Milestone 3")
    c = st.columns(4, gap="small")
    kpic(c[0], "Recommended DCs", NET["rec_dcs"].replace("+", " · "), "Close 3 of 6 distribution centres", "grey")
    kpic(c[1], "Annual saving", f"PKR {NET['saving'] / 1e3:,.0f}k", f"{NET['saving_pct']:.1%} of network cost · range {NET['sens_min'] / 1e3:,.0f}–{NET['sens_max'] / 1e3:,.0f}k", "green")
    kpic(c[2], "Freight CO₂e", f"{ESG_NET.loc['MILP', 'vs']:+.1f}%", "vs current network · cost and carbon trade off", "amber")
    kpic(c[3], "Resilience", "No backup", "If one DC is lost the 3-DC plan is infeasible", "red")
    with st.expander("MILP stress tests"):
        t = SCEN[["scenario", "plan", "status", "open_dcs", "fill_rate", "cost_per_unit_served", "saving_vs_scenario_baseline_annual", "note"]].copy()
        t["fill_rate"] = t.fill_rate * 100
        t.columns = ["Scenario", "Plan", "Status", "Open DCs", "Fill rate %", "Cost per pouch (PKR)", "Annual saving (PKR)", "Note"]
        table(t, **{"Fill rate %": "%.1f", "Cost per pouch (PKR)": "%.2f", "Annual saving (PKR)": "%,.0f"})

# ================================================================ PROCUREMENT
with proc:
    c = st.columns(4)
    kpi(c[0], "Median PR → PO", f"{k('Median PR to PO issue'):.0f} days", "Target ≤ 5 days", "green")
    kpi(c[1], "On-time delivery", f"{k('On-time delivery'):.1f}%", "Target ≥ 95%", "amber" if k("On-time delivery") >= 85 else "red")
    kpi(c[2], "Price variance vs standard", f"PKR {k('PPV vs BOM v1.0 standard'):.2f}m", f"{k('PPV % of standard'):.1f}% above standard cost", "amber")
    kpi(c[3], "3-way match exceptions", f"{k('3-way match exception rate'):.1f}%", "Target ≤ 5%", "amber")

    st.markdown('<div style="margin:12px 0 4px;color:#341539;font-weight:700">Filter and drill down</div>', unsafe_allow_html=True)
    fc1, fc2 = st.columns(2)
    cats = ["All categories"] + sorted(F.category.dropna().unique())
    sel_cat = fc1.selectbox("Supplier category", cats, key="f_cat")
    Fp = F if sel_cat == "All categories" else F[F.category == sel_cat]
    sup_rank = Fp.groupby("supplier_name").committed_spend_PKR.sum().sort_values(ascending=False)
    sel_sup = fc2.selectbox("Drill into one supplier", ["None"] + list(sup_rank.index), key="f_sup")
    SC_F = SCORE if sel_cat == "All categories" else SCORE[SCORE.category == sel_cat]
    if sel_sup != "None":
        row = SCORE[SCORE.supplier_name == sel_sup]
        Fs = F[F.supplier_name == sel_sup]
        os_ = Fs[Fs.line_status != "closed"].copy()
        os_["days_overdue"] = (CUT - os_.promised_date).dt.days
        c = st.columns(5)
        r0 = row.iloc[0] if len(row) else None
        kpi(c[0], "Spend", f"PKR {Fs.committed_spend_PKR.sum() / 1e6:,.2f}m", f"{Fs.committed_spend_PKR.sum() / F.committed_spend_PKR.sum():.1%} of total", "grey")
        if r0 is not None:
            kpi(c[1], "OTIF", f"{r0.otif_pct:.1f}%", "Target ≥ 95%", "red" if r0.otif_pct < 90 else "amber" if r0.otif_pct < 95 else "green")
            kpi(c[2], "Quality accepted", f"{r0.quality_accept_pct:.1f}%", "Share of qty lines without rejection", "green" if r0.quality_accept_pct >= 97 else "amber")
            kpi(c[3], "Score / grade", f"{r0.score_0_100:.0f} · {r0.grade}", "Supplier scorecard (M4)", "red" if r0.grade == "C" else "amber" if r0.grade == "B" else "green")
        kpi(c[4], "Open PO lines", f"{len(os_)}", f"{(os_.days_overdue > 0).sum()} past promised date", "red" if (os_.days_overdue > 90).any() else "grey")
        if len(os_):
            t = os_.sort_values("days_overdue", ascending=False)[["po_line_id", "material_id", "name", "line_value_PKR", "promised_date", "days_overdue"]].copy()
            t["promised_date"] = t.promised_date.dt.strftime("%d %b %Y")
            t.columns = ["PO line", "Material", "Name", "Value (PKR)", "Promised", "Days late"]
            st.markdown(f"**Open POs with {sel_sup}**")
            table(t, **{"Value (PKR)": "%,.0f"})
    closed = Fp[Fp.last_grn_date.notna()].copy()
    closed["month"] = closed.last_grn_date.dt.to_period("M").dt.to_timestamp()
    trend = closed.groupby("month").agg(otif=("otif_flag", lambda x: (x == "Y").mean() * 100)).reset_index()
    line = alt.Chart(trend).mark_line(color=PLUM, point=alt.OverlayMarkDef(color=PLUM, size=40), strokeWidth=3).encode(
        x=alt.X("month:T", title=None, axis=alt.Axis(format="%b %y")),
        y=alt.Y("otif:Q", title="OTIF %", scale=alt.Scale(domain=[min(70, 5 * int(trend.otif.min() // 5)), 100])),
        tooltip=[alt.Tooltip("month:T", format="%b %Y"), alt.Tooltip("otif:Q", format=".1f")])
    target = alt.Chart(pd.DataFrame({"y": [95]})).mark_rule(color=MILI, strokeDash=[6, 4], strokeWidth=2).encode(y="y:Q")
    left, right = st.columns(2)
    left.markdown(f"**Monthly supplier OTIF vs 95% target** · {sel_cat}")
    left.altair_chart((line + target).properties(height=300, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA")
                      .configure_view(stroke=None), width="stretch", theme=None)
    left.caption("Never reaches target in 24 months: a structural supplier problem, not a bad month.")

    sc = SC_F.copy()
    sc["spend_m"] = sc.spend_PKR / 1e6
    quad = alt.Chart(sc).mark_circle(opacity=.85, stroke="#fff").encode(
        x=alt.X("spend_m:Q", title="Spend (PKR m, log scale)", scale=alt.Scale(type="log")),
        y=alt.Y("otif_pct:Q", title="OTIF %", scale=alt.Scale(domain=[55, 100])),
        size=alt.Size("spend_m:Q", legend=None, scale=alt.Scale(range=[40, 900])),
        color=alt.Color("grade:N", title="Grade", scale=alt.Scale(domain=["A", "B", "C"], range=[MILI, YELLOW, CHILLI])),
        tooltip=["supplier_name", "category", alt.Tooltip("spend_m", format=",.2f", title="Spend PKR m"),
                 alt.Tooltip("otif_pct", format=".1f", title="OTIF %"), alt.Tooltip("score_0_100", format=".0f", title="Score")])
    rule = alt.Chart(pd.DataFrame({"y": [95]})).mark_rule(color=CHILLI, strokeDash=[6, 4]).encode(y="y:Q")
    right.markdown("**Supplier risk quadrant: spend vs delivery**")
    right.altair_chart((quad + rule).properties(height=300, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                       .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA")
                       .configure_legend(labelColor="#3D0C30", titleColor=PLUM_DARK).configure_view(stroke=None),
                       width="stretch", theme=None)
    right.caption("Bottom-right = big spend, weak delivery: the suppliers to review first. Hover for names.")

    left, right = st.columns(2)
    open_f = open_ if sel_cat == "All categories" else open_[open_.category == sel_cat]
    bins = pd.cut(open_f.days_overdue, [-999, 0, 30, 90, 365, 9999],
                  labels=["Not yet due", "1–30 days late", "31–90 days late", "91–365 days late", "Over 1 year late"])
    age = open_f.groupby(bins, observed=False).agg(lines=("po_line_id", "count")).reset_index().rename(columns={"days_overdue": "age"})
    age_c = alt.Chart(age).mark_bar(cornerRadiusEnd=4, height=26).encode(
        x=alt.X("lines:Q", title="Open PO lines"), y=alt.Y("age:N", sort=list(age.age), title=None),
        color=alt.Color("age:N", legend=None, scale=alt.Scale(domain=list(age.age), range=[MILI, YELLOW, CHILLI_ORANGE, CHILLI, PLUM_DARK])),
        tooltip=["age", "lines"])
    left.markdown("**Open PO lines by age vs promised date**")
    left.altair_chart(age_c.properties(height=230, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA", labelLimit=200)
                      .configure_view(stroke=None), width="stretch", theme=None)
    grp = "category" if sel_cat == "All categories" else "supplier_name"
    sp = Fp.groupby(grp).committed_spend_PKR.sum().sort_values(ascending=False).head(8).reset_index()
    right.markdown("**Spend by supplier category**" if grp == "category" else f"**Spend by supplier · {sel_cat}**")
    right.altair_chart(bar(sp.assign(spend_m=sp.committed_spend_PKR / 1e6), "spend_m", grp, PLUM, "PKR million"),
                       width="stretch", theme=None)

    question("Rs", "Payment terms and discount opportunities", "KPIs: all suppliers · chart follows the category filter")
    c = st.columns(4)
    kpi(c[0], "Early-payment discounts missed", f"PKR {k('Early-payment discount leakage') * 1e3:,.0f}k", "2/10 Net 30 terms not used · 2 years", "amber")
    kpi(c[1], "Volume discounts not applied", f"PKR {k('Volume discount not applied on invoice') * 1e3:,.0f}k", f"PKR {k('of which still unrecovered (open)') * 1e3:,.0f}k still to recover", "amber")
    kpi(c[2], "Payments after due date", f"{k('Payments after due date'):.1f}%", "Of payment allocations · supplier goodwill risk", "amber")
    kpi(c[3], "Overdue payables", f"PKR {k('Overdue balance at cut-off') * 1e3:,.0f}k", "Open and past due at cut-off", "amber")
    pt = Fp.groupby("payment_terms").committed_spend_PKR.sum().sort_values(ascending=False).reset_index()
    left, right = st.columns([3, 2])
    left.markdown("**Spend by payment terms**")
    left.altair_chart(bar(pt.assign(spend_m=pt.committed_spend_PKR / 1e6), "spend_m", "payment_terms", BLUE, "PKR million"), width="stretch", theme=None)
    right.markdown("""
**Actions**
- Pay **2/10 Net 30** invoices within 10 days: 2% off with no extra cost.
- Check every invoice against the agreed volume discount before paying.
- Clear overdue payables first with suppliers rated A and B, to protect priority.
""")

    with st.expander("Supplier scorecard (lowest score first)"):
        t = SCORE.sort_values("score_0_100")[["supplier_name", "category", "spend_PKR", "otif_pct", "quality_accept_pct", "score_0_100", "grade"]].copy()
        t["spend_PKR"] = t.spend_PKR / 1e6
        t.columns = ["Supplier", "Category", "Spend (PKR m)", "OTIF %", "Quality accepted %", "Score /100", "Grade"]
        table(t, **{"Spend (PKR m)": "%.2f", "OTIF %": "%.1f", "Quality accepted %": "%.1f", "Score /100": "%.0f"})
    with st.expander("Kraljic segmentation and sourcing strategy"):
        t = SEG[["material_id", "name", "spend_share_pct", "supply_risk_0_100", "kraljic_segment", "recommended_strategy"]].copy()
        t.columns = ["Material", "Name", "Spend share %", "Supply risk /100", "Segment", "Recommended strategy"]
        table(t, **{"Spend share %": "%.1f", "Supply risk /100": "%.0f"})

# ================================================================ INVENTORY
with inv:
    c = st.columns(4)
    kpi(c[0], "Inventory value (SS + Q/2)", f"PKR {MS['inv'] / 1e6:,.2f}m", f"{(MS['inv'] / MB['inv'] - 1) * 100:+.1f}% vs base case",
        "amber" if MS["inv"] > MB["inv"] * 1.05 else "green")
    kpi(c[1], "Expedite incoming PO", f"{(P.status == 'Expedite incoming PO').sum()}", "On-hand below safety stock", "red" if (P.status == "Expedite incoming PO").any() else "green")
    kpi(c[2], "Order now", f"{(P.status == 'Order now').sum()}", f"PKR {MS['cash'] / 1e6:,.2f}m to release", "red" if (P.status == "Order now").any() else "green")
    kpi(c[3], "Production plan attainment", f"{attain:.1%}", "Target ≥ 95%", "red")


    question("D", "Demand versus availability", "Milestone 1 forecast → BOM → materials needed vs stock")
    fut = FC[FC.Type == "Future"].copy()
    wk = float(fut.Forecast.iloc[0]) * (1 + S.dem / 100)
    c = st.columns(4)
    kpi(c[0], "Forecast demand, next 12 weeks", f"{wk * 12:,.0f}", f"{wk:,.0f} pouches/week · Naive model (M1)" + (f" · scenario {S.dem:+d}%" if S.dem else ""), "grey")
    kpi(c[1], "Forecast accuracy", f"{100 - FORECAST_WAPE:.1f}%", "12-week holdout, WAPE 6.98% · re-checked", "green")
    rq = REQ.copy()
    rq["weeks_covered"] = rq.available / (rq.need_12w / 12 * (1 + S.dem / 100))
    rq["lead_weeks"] = (rq.lead_mean_days + S.lead) / 7
    short = rq[rq.weeks_covered < rq.lead_weeks]
    kpi(c[2], "Materials covering less than lead time", f"{len(short)}", ", ".join(short.component_name.str.replace(" - empty, purchased", "", regex=False).head(3)) or "None", "red" if len(short) else "green")
    kpi(c[3], "80/20 supply plan (M1)", f"{wk * 12 * .8:,.0f}", "Commit 80% now, keep 20% flexible", "grey")
    act = FC[FC.Type == "Actual"].tail(52)
    hold = FC[FC.Type == "Holdout"]
    fut = fut.assign(F=wk, lo=wk * .8, hi=wk * 1.2)
    band = alt.Chart(fut).mark_area(color=YELLOW, opacity=.35).encode(x="Week_Start_Date:T", y="lo:Q", y2="hi:Q")
    l_act = alt.Chart(act).mark_line(color=PLUM, strokeWidth=2.5).encode(
        x=alt.X("Week_Start_Date:T", title=None, axis=alt.Axis(format="%b %y")), y=alt.Y("Actual_Demand:Q", title="Pouches per week"),
        tooltip=[alt.Tooltip("Week_Start_Date:T", format="%d %b %Y"), alt.Tooltip("Actual_Demand:Q", format=",.0f")])
    l_hold = alt.Chart(hold).mark_line(color=CHILLI_ORANGE, strokeDash=[5, 3], strokeWidth=2.5).encode(x="Week_Start_Date:T", y="Naive_Forecast:Q")
    l_fut = alt.Chart(fut).mark_line(color=CHILLI, strokeWidth=3).encode(x="Week_Start_Date:T", y="F:Q",
        tooltip=[alt.Tooltip("Week_Start_Date:T", format="%d %b %Y"), alt.Tooltip("F:Q", format=",.0f", title="Forecast")])
    left, right = st.columns([3, 2])
    left.markdown("**Weekly demand: last 52 weeks actual (plum), holdout test (orange dashes), next 12 weeks forecast (red, ±20% band)**")
    left.altair_chart((band + l_act + l_hold + l_fut).properties(height=280, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA").configure_view(stroke=None),
                      width="stretch", theme=None)
    right.markdown("**Weeks of forecast demand covered by stock + open orders**")
    t = rq.sort_values("weeks_covered").head(8)[["component_name", "weeks_covered", "lead_weeks", "need_12w", "available", "component_uom"]].copy()
    t["component_name"] = t.component_name.str.replace(" - empty, purchased", "", regex=False)
    t.columns = ["Material", "Weeks covered", "Lead time (weeks)", "Need, 12 weeks", "On hand + on order", "Unit"]
    with right:
        table(t, **{"Weeks covered": "%.1f", "Lead time (weeks)": "%.1f", "Need, 12 weeks": "%,.0f", "On hand + on order": "%,.0f"})
    right.caption("Covered < lead time means an order must be placed now. Move the demand or lead-time slider to see it change.")

    question("S", "Stock health", "days of cover on hand vs supplier lead time")
    fi1, fi2 = st.columns(2)
    f_cls = fi1.multiselect("Criticality class", ["A", "B", "C"], default=["A", "B", "C"], key="f_cls")
    types = sorted(P.type.unique())
    f_typ = fi2.multiselect("Material type", types, default=types, key="f_typ")
    PF = P[P.criticality_class.isin(f_cls) & P.type.isin(f_typ)]
    if PF.empty:
        st.info("No materials match these filters.")
        PF = P
    h = PF.copy()
    h["label"] = h.name.str.replace(" - empty, purchased", "", regex=False) + " (" + h.criticality_class + ")"
    h["cover"] = h.days_cover.clip(lower=0.6, upper=60)   # tiny stub so zero stock is still visible
    ORDER = list(h.sort_values("days_cover").label)
    STAT = ["Expedite incoming PO", "Order now", "Watch", "OK"]
    bars = alt.Chart(h).mark_bar(cornerRadiusEnd=4, height=16).encode(
        x=alt.X("cover:Q", title="Days of cover on hand (capped at 60)"),
        y=alt.Y("label:N", sort=ORDER, title=None),
        color=alt.Color("status:N", title="Status", scale=alt.Scale(domain=STAT, range=[CHILLI, CHILLI_ORANGE, YELLOW, MILI])),
        tooltip=[alt.Tooltip("name"), "status", alt.Tooltip("days_cover", format=".1f", title="Days of cover"),
                 alt.Tooltip("L", format=".0f", title="Lead time (days)"), alt.Tooltip("on_order_qty", format=",.0f", title="On order")])
    ticks = alt.Chart(h).mark_tick(color=PLUM_DARK, thickness=3, size=20).encode(
        x="L:Q", y=alt.Y("label:N", sort=ORDER, title=None))
    st.altair_chart((bars + ticks).properties(height=26 * len(h), background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                    .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA", labelLimit=260)
                    .configure_legend(labelColor="#3D0C30", titleColor=PLUM_DARK, orient="top").configure_view(stroke=None),
                    width="stretch", theme=None)
    st.caption("Dark tick = supplier lead time. A bar shorter than its tick means stock runs out before a new order could arrive. (A/B/C) = criticality.")

    ex = PF[PF.status != "OK"].sort_values("days_cover")
    st.markdown(f"**Exceptions: {len(ex)} materials need attention**")
    if len(ex):
        t = ex[["name", "criticality_class", "status", "closing_qty", "on_order_qty", "uom", "days_cover", "L", "SS", "ROP", "order_qty_now"]].copy()
        t.columns = ["Material", "Class", "Action", "On hand", "On order", "Unit", "Days of cover", "Lead time (d)", "Safety stock", "Reorder point", "Order qty now"]
        table(t, **{c_: "%.1f" for c_ in ["On hand", "On order", "Days of cover", "Safety stock", "Reorder point", "Order qty now"]} | {"Lead time (d)": "%.0f"})
    question("X", "Excess and slow-moving stock", "working capital that could be released")
    xs = PF.copy()
    xs["max_level"] = xs.ROP + xs.Q
    xs["excess_qty"] = (xs.closing_qty - xs.max_level).clip(lower=0)
    xs["excess_PKR"] = xs.excess_qty * xs.std_cost_PKR
    xs["slow"] = xs.days_cover > 60
    flag = xs[(xs.excess_qty > 0) | xs.slow].sort_values("excess_PKR", ascending=False)
    c = st.columns(3)
    kpi(c[0], "Materials above maximum level", f"{(xs.excess_qty > 0).sum()}", "On hand > reorder point + order size", "amber" if (xs.excess_qty > 0).any() else "green")
    kpi(c[1], "Excess stock value", f"PKR {xs.excess_PKR.sum() / 1e3:,.0f}k", "Cash tied up above the policy maximum", "amber" if xs.excess_PKR.sum() > 0 else "green")
    kpi(c[2], "Slow-moving (> 60 days of cover)", f"{int(xs.slow.sum())}", "Review order sizes and MOQs", "amber" if xs.slow.any() else "green")
    if len(flag):
        t = flag[["name", "criticality_class", "type", "closing_qty", "uom", "days_cover", "max_level", "excess_qty", "excess_PKR"]].copy()
        t.columns = ["Material", "Class", "Type", "On hand", "Unit", "Days of cover", "Max level", "Excess qty", "Excess (PKR)"]
        table(t, **{"On hand": "%.1f", "Days of cover": "%.0f", "Max level": "%.1f", "Excess qty": "%.1f", "Excess (PKR)": "%,.0f"})
        st.caption("Action: pause replenishment for excess items, lower order sizes or MOQs for slow movers, and move stock between DCs before writing off.")
    with st.expander("All materials and the live policy"):
        st.markdown(f"SS = z·√(L·σd² + d²·σL²) · ROP = d·L + SS · z(A) = {ZMAP[S.svc]:.2f}, z(B/C) = {ZMAP[S.svc_bc]:.2f}")
        t = PF[["material_id", "name", "criticality_class", "status", "closing_qty", "on_order_qty", "d", "days_cover", "SS", "ROP", "Q"]].copy()
        t.columns = ["ID", "Material", "Class", "Action", "On hand", "On order", "Daily use", "Days of cover", "Safety stock", "Reorder point", "Order size"]
        table(t, **{c_: "%.1f" for c_ in ["On hand", "On order", "Daily use", "Days of cover", "Safety stock", "Reorder point", "Order size"]})
    st.caption("Inventory −10% challenge: lowering service level alone saves about 8%. Reaching 10% also needs smaller orders on B/C items. "
               "A-class materials (glucose, sugar, gelatin, film, display box) stay protected.")

# ================================================================ RISK
with risk:
    question("R", "Risk heat map", "likelihood × impact, scored 1–5 by the team using the evidence shown")
    film_short = bool((P.material_id.eq("PKG-001") & P.status.eq("Expedite incoming PO")).any())
    RISKS = pd.DataFrame([
        ("Gelatin supplier concentration", 4, 5, "Top supplier 73% of gelatin spend", "CPO"),
        ("Stale open POs", 5, 3, f"{len(stale)} lines > 90 days late", "Procurement"),
        ("Printed film stock-out", 4 if film_short else 2, 4, "On hand below safety stock" if film_short else "Covered", "Procurement"),
        ("Glucose shortages stop production", 4, 4, f"{lost.k_pouches.iloc[0]:,.0f}k pouches lost in 3 yrs", "Supply planning"),
        ("Supplier OTIF below target", 4, 3, f"OTIF {otif:.1f}% vs 95%", "Procurement"),
        ("Loss of a distribution centre", 2, 5, "3-DC plan infeasible if one DC is lost", "COO"),
        ("Demand surge beyond plant capacity", 3, 4, f"Fill rate {net_fill:.0%} at +20% demand (MILP)", "COO"),
        ("Off-contract buying", 4, 2, f"PKR {off_contract:.2f}m off contract", "Procurement"),
        ("Flooding or extreme heat damages stock", 3, 4, "Named by IIL itself (Annual Report 2025 p.95)", "Operations"),
    ], columns=["Risk", "Likelihood", "Impact", "Evidence", "Owner"])
    RISKS["Score"] = RISKS.Likelihood * RISKS.Impact
    RISKS["Level"] = np.select([RISKS.Score >= 15, RISKS.Score >= 8], ["High", "Medium"], "Low")
    grid = pd.DataFrame([(l_, i_, l_ * i_) for l_ in range(1, 6) for i_ in range(1, 6)], columns=["L", "I", "s"])
    grid = grid.assign(x0=grid.L - .5, x1=grid.L + .5, y0=grid.I - .5, y1=grid.I + .5)
    heat = alt.Chart(grid).mark_rect(stroke="#fff", strokeWidth=3).encode(
        x=alt.X("x0:Q", title="Likelihood →", scale=alt.Scale(domain=[.5, 5.5]), axis=alt.Axis(values=[1, 2, 3, 4, 5], grid=False, format="d")),
        x2="x1", y=alt.Y("y0:Q", title="Impact →", scale=alt.Scale(domain=[.5, 5.5]), axis=alt.Axis(values=[1, 2, 3, 4, 5], grid=False, format="d")),
        y2="y1", color=alt.Color("s:Q", legend=None, scale=alt.Scale(domain=[1, 8, 15, 25], range=["#DDEFC9", "#FFF2B3", "#FFC9A6", "#F4A3A3"])))
    jit = RISKS.groupby(["Likelihood", "Impact"]).cumcount()
    RISKS["n"] = (RISKS.index + 1).astype(str)
    pts = RISKS.assign(px=RISKS.Likelihood + jit * .3 - .15 * (RISKS.groupby(["Likelihood", "Impact"]).Risk.transform("count") - 1))
    dots = alt.Chart(pts).mark_circle(size=560, color=PLUM, opacity=.95).encode(
        x="px:Q", y="Impact:Q", tooltip=["Risk", "Evidence", "Owner", "Score"])
    nums = alt.Chart(pts).mark_text(color="#fff", fontWeight="bold", fontSize=13).encode(x="px:Q", y="Impact:Q", text="n")
    left, right = st.columns([2, 3])
    left.altair_chart((heat + dots + nums).properties(height=360, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, labelAngle=0).configure_view(stroke=None),
                      width="stretch", theme=None)
    with right:
        t = RISKS.sort_values("Score", ascending=False)[["n", "Risk", "Level", "Score", "Evidence", "Owner"]].rename(columns={"n": "#"})
        table(t)

    question("ML", "PO delay prediction: honest status", "")
    MLC = pd.read_csv(os.path.join(ML, "ml_model_comparison.csv"))
    MLP_ = pd.read_csv(os.path.join(ML, "ml_threshold_policies.csv"))
    st.markdown("Target: **is a PO line late?** (last receipt after promised date). Features: only facts known when the PO is issued "
                "(supplier history, material, origin, lead time, value, month). Train on POs issued before Jan 2026, test on Jan–Jun 2026.")
    left, right = st.container(), st.container()
    mc = MLC.rename(columns={"model": "Model", "test_ROC_AUC": "ROC-AUC (0.5 = coin flip)", "test_PR_AUC": "PR-AUC",
                             "late_rate_baseline_PR_AUC": "PR-AUC of random guess"})[["Model", "ROC-AUC (0.5 = coin flip)", "PR-AUC", "PR-AUC of random guess"]]
    with left:
        st.markdown("**Three models, same data: none beats chance**")
        table(mc, **{"ROC-AUC (0.5 = coin flip)": "%.3f", "PR-AUC": "%.3f", "PR-AUC of random guess": "%.3f"})
        st.caption("The neural network (our deep learning test) scored lowest. More complexity added nothing, so we did not deploy it.")
    pt = MLP_.copy()
    pt["recall"] = pt.recall * 100
    pt["cost_PKR"] = pt.cost_PKR / 1e6
    pt = pt[["policy", "TP_caught", "FN_missed", "FP_false_alarms", "recall", "cost_PKR"]]
    pt.columns = ["Policy (test period)", "Late POs caught", "Missed (false negatives)", "False alarms", "Recall %", "Cost (PKR m)"]
    with right:
        st.markdown("**Which alert policy costs least?**")
        table(pt, **{"Recall %": "%.0f", "Cost (PKR m)": "%.2f"})
        st.caption("ASSUMED costs: a missed late PO PKR 50,000 (disruption, expediting); a false alarm PKR 2,000 (a buyer's call). "
                   "Because a miss costs 25× a false alarm and the model cannot tell late from on-time, following up every PO is cheapest.")
    st.info("Decision: no ML model is deployed. POs are prioritised by business rules (days overdue × material criticality). "
            "Better predictors would need new data, e.g. supplier dispatch notices (ASN), port congestion and FX events.")
    if R is not None:
        st.markdown("**Five POs needing immediate attention** (recently late, A-class first, highest value)")
        t = TOP5[["po_line_id", "supplier_id", "material_id", "criticality_class", "line_value_PKR", "promised_date", "days_overdue"]].copy()
        t["promised_date"] = t.promised_date.dt.strftime("%d %b %Y")
        t.columns = ["PO line", "Supplier", "Material", "Class", "Value (PKR)", "Promised", "Days late"]
        table(t, **{"Value (PKR)": "%,.0f"})
        with st.expander("Full prioritised PO risk register"):
            t = R.sort_values(["Priority", "line_value_PKR"], ascending=[True, False])[
                ["Priority", "po_line_id", "supplier_id", "material_id", "criticality_class", "line_value_PKR", "days_overdue", "risk"]].copy()
            t.columns = ["Priority", "PO line", "Supplier", "Material", "Class", "Value (PKR)", "Days late", "Model score"]
            table(t, **{"Value (PKR)": "%,.0f", "Model score": "%.2f"})
    else:
        st.error("Run 05- Capstone/ml/01_PO_Delay_Baseline.ipynb first to create po_risk_register.csv")

    question("ESG", "Sustainability and governance", "SECP ESG Disclosure Guidelines · added with faculty approval")
    e = ESG.set_index("indicator")
    v = lambda n: e.loc[n, "value"]
    c = st.columns(4)
    kpi(c[0], "Freight CO₂e, recommended network", f"{float(v('Freight CO2e, recommended MILP network')):.2f} t/yr",
        f"{v('Freight CO2e per pouch, recommended')} g per pouch · +1.6% vs current", "amber")
    kpi(c[1], "Plastic film", f"{float(v('Plastic film per year (FY2026)')):.2f} t/yr", f"{v('Plastic film per pouch')} g multi-layer film per pouch", "amber")
    kpi(c[2], "Local sourcing", f"{float(v('Local sourcing share')):.1f}%", "Share of spend with Pakistani suppliers", "green")
    kpi(c[3], "On-contract buying", f"{float(v('On-contract buying')):.1f}%", f"PKR {v('Off-contract spend')}m off contract · {v('3-way-match exceptions')}% match exceptions", "amber")
    left, right = st.columns([3, 2])
    co = ESG_NET.reset_index()
    co["design"] = co.model.str.replace(r"^(LP-A|LP-B|MILP): ?", "", regex=True).str.replace("Baseline (as-is rule)", "Current network (6 DCs)", regex=False)
    co.loc[co.key == "MILP", "design"] = "Recommended MILP (3 DCs)"
    co.loc[co.key == "LP-B", "design"] = "6 DCs + co-packer"
    co = co[co.key != "LP-A"]
    cc = alt.Chart(co).mark_bar(cornerRadiusEnd=4, height=28).encode(
        x=alt.X("tCO2e_per_year:Q", title="Freight t CO₂e per year"), y=alt.Y("design:N", sort="-x", title=None),
        color=alt.Color("design:N", legend=None, scale=alt.Scale(domain=list(co.design), range=[PLUM, MILI, CHILLI])),
        tooltip=["design", alt.Tooltip("tCO2e_per_year", format=".2f"), alt.Tooltip("g_CO2e_per_pouch", format=".2f", title="g per pouch"),
                 alt.Tooltip("vs", format="+.1f", title="% vs current")])
    left.markdown("**Freight CO₂e by network design**")
    left.altair_chart(cc.properties(height=170, background="#FFFFFF", padding={"left": 10, "right": 18, "top": 10, "bottom": 10})
                      .configure_axis(labelColor="#3D0C30", titleColor=PLUM_DARK, gridColor="#EFE3EA", labelLimit=260)
                      .configure_view(stroke=None), width="stretch", theme=None)
    right.markdown("""
**What it means**
- The cheapest network is **not** the greenest: closing 3 DCs saves PKR 564k/yr but adds 1.6% freight CO₂e.
- A co-packer would cut freight CO₂e by about 32%.
- For an 18 g sweet, **packaging (1.43 t of plastic film a year) matters more than trucks**.
- Governance is the weakest pillar: off-contract buying, match exceptions and 209 stale POs.
""")
    st.markdown('<div style="margin:6px 0;color:#341539;font-weight:700">What Ismail Industries itself discloses '
                '<span class="pill" style="background:#3D56A5;float:none">REAL · Annual Report 2025</span></div>', unsafe_allow_html=True)
    c = st.columns(3)
    kpi(c[0], "Solar capacity at factories", f"{float(rv('Solar generation capacity at factories')):.2f} MW", "p.100", "green")
    kpi(c[1], "Candyland certification", "ISO 22000 · Halal", "SANHA halal, all Candyland products · p.131", "green")
    kpi(c[2], "Quantified GHG, energy, water", "Not yet reported", "Company cites data-collection challenges · p.80", "amber")
    st.caption("Our freight CO₂e estimate fills part of the gap the company names on p.80: a supply-chain view of Scope 3 transport emissions.")
    with st.expander("All ESG indicators and method"):
        t = ESG.copy(); t.columns = ["Pillar", "Indicator", "Value", "Unit", "Note"]
        table(t)
        st.caption("Freight CO₂e = tonne-km from the Milestone 3 network flows × 0.10614 kg CO₂e/t-km (UK DEFRA/BEIS 2022, diesel HGV average laden). "
                   "The comparison between designs is more reliable than the absolute tonnes. No energy, water or workforce data exist, so those areas are out of scope.")
