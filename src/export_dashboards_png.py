"""Static PNG exports of the three dashboards (Python-rendered from the same outputs as the Excel dashboards).
Run: python src/export_dashboards_png.py
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import config as C

OUTD = C.ROOT / "dashboards"; OUTD.mkdir(exist_ok=True)
sh = pd.read_csv(C.DATA / "shipments.csv"); mc = pd.read_csv(C.OUT / "model_comparison.csv")
ut = pd.read_csv(C.OUT / "utilisation_monthly.csv"); sc = pd.read_csv(C.OUT / "scenario_results.csv"); sn = pd.read_csv(C.OUT / "sensitivity_top5.csv")
sh["month"] = pd.to_datetime(sh.order_date).dt.to_period("M").astype(str); sh["tkm"] = sh.tonnes * sh.road_km
NAVY, GREY, RED = "#1F3864", "#A6A6A6", "#C00000"
REC = mc[mc.model.str.startswith("MILP")].iloc[0]; BASE = mc.iloc[0]


def frame(title):
    fig = plt.figure(figsize=(16, 9)); fig.suptitle(title, fontsize=16, fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.93, C.DISCLAIMER, color=RED, fontsize=9, style="italic")
    return fig


def tiles(fig, items):
    for i, (lab, val) in enumerate(items):
        ax = fig.add_axes([0.01 + i * 0.165, 0.80, 0.155, 0.1]); ax.axis("off"); ax.add_patch(plt.Rectangle((0, 0), 1, 1, color="#DDEBF7"))
        ax.text(0.05, 0.68, lab, fontsize=9, fontweight="bold"); ax.text(0.05, 0.2, val, fontsize=15, fontweight="bold", color=NAVY)


# Distribution manager
s2 = sh[sh.echelon == "secondary"]
fig = frame("Distribution Manager - lanes, cost/tonne-km, OTIF, exceptions (as-is synthetic operations, Jul-2024 to Jun-2026)")
tiles(fig, [("Secondary shipments", f"{len(s2):,}"), ("Pouches shipped", f"{s2.shipped_qty_pouches.sum():,}"),
            ("Freight PKR", f"{s2.freight_pkr.sum():,.0f}"), ("PKR / tonne-km", f"{s2.freight_pkr.sum() / s2.tkm.sum():.1f}"),
            ("On-time / OTIF", f"{s2.on_time.mean():.1%} / {s2.otif.mean():.1%}"), ("Primary on-time", f"{sh[sh.echelon == 'primary'].on_time.mean():.1%}")])
z = s2.groupby("destination").agg(otif=("otif", "mean"), ppu=("freight_pkr", "sum"), q=("shipped_qty_pouches", "sum"))
z["ppu"] = z.ppu / z.q; names = {k: v[0] for k, v in C.ZONES.items()}
ax = fig.add_axes([0.05, 0.42, 0.42, 0.32]); ax.bar([names[i] for i in z.index], z.otif, color=NAVY); ax.set_title("OTIF by zone"); ax.set_ylim(0, 1)
ax.tick_params(axis="x", rotation=60, labelsize=8); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
ax = fig.add_axes([0.55, 0.42, 0.42, 0.32]); ax.bar([names[i] for i in z.index], z.ppu, color=GREY); ax.set_title("Secondary freight PKR per pouch by zone")
ax.tick_params(axis="x", rotation=60, labelsize=8)
m = s2.groupby("month").agg(otif=("otif", "mean"), late=("on_time", lambda x: (x == 0).sum()), short=("in_full", lambda x: (x == 0).sum()))
ax = fig.add_axes([0.05, 0.08, 0.42, 0.22]); ax.plot(m.index, m.otif, color=NAVY); ax.set_title("OTIF trend"); ax.tick_params(axis="x", rotation=90, labelsize=7)
ax = fig.add_axes([0.55, 0.08, 0.42, 0.22]); ax.bar(m.index, m.short, color=RED, label="short (not in full)"); ax.bar(m.index, m.late, bottom=m.short, color=GREY, label="late")
ax.set_title("Exceptions per month (lines)"); ax.legend(fontsize=8); ax.tick_params(axis="x", rotation=90, labelsize=7)
fig.savefig(OUTD / "dashboard_distribution_manager.png", dpi=110); plt.close(fig)

# COO
fig = frame("COO - utilisation, bottlenecks and disruption scenarios (modelled)")
tiles(fig, [("Landed cost PKR/yr (rec.)", f"{REC.total_landed_cost / 2:,.0f}"), ("Fill (capacity)", f"{REC.fill_rate:.1%}"),
            ("Open DCs (rec.)", REC.open_dcs), ("HUB avg utilisation", f"{ut[(ut.model == REC.model) & (ut.node == 'HUB')].utilisation.mean():.0%}"),
            ("Lost sales units/yr", f"{REC.lost_sales_units / 2:,.0f}"), ("Avg sec. lead days", f"{REC.avg_secondary_lead_days:.2f}")])
u = ut[ut.node_type == "dc"].groupby(["model", "node"]).utilisation.mean().unstack(0)
ax = fig.add_axes([0.05, 0.42, 0.42, 0.32])
u[[BASE.model, REC.model]].plot.bar(ax=ax, color=[GREY, NAVY]); ax.set_title("Average DC utilisation: baseline vs recommended")
ax.legend(["Baseline", "Recommended"], fontsize=8); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
h = ut[(ut.node == "HUB") & (ut.model == BASE.model)]
ax = fig.add_axes([0.55, 0.42, 0.42, 0.32]); ax.plot(h.month, h.utilisation, color=RED); ax.axhline(1, ls="--", color="k"); ax.set_title("HUB utilisation by month")
ax.tick_params(axis="x", rotation=90, labelsize=7); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1))
ax = fig.add_axes([0.05, 0.06, 0.92, 0.25]); ax.axis("off")
tab = []
for sid in sc.scenario_id.unique():
    g = sc[sc.scenario_id == sid].set_index("plan")
    f = lambda p: ("INFEASIBLE" if g.at[p, "status"] != "Optimal" else f"{g.at[p, 'total_cost_incl_penalty'] / 2:,.0f}")
    tab.append([g.scenario.iloc[0], f("Baseline (as-is rule)"), f("Recommended design, flows re-optimised"), f("Fully re-optimised MILP"),
                g.at["Fully re-optimised MILP", "open_dcs"] if g.at["Fully re-optimised MILP", "status"] == "Optimal" else "INFEASIBLE"])
t = ax.table(cellText=tab, colLabels=["Scenario", "Baseline PKR/yr", "Recommended design PKR/yr", "Re-optimised PKR/yr", "Re-optimised DCs"], loc="center")
t.auto_set_font_size(False); t.set_fontsize(9); t.scale(1, 1.4)
fig.savefig(OUTD / "dashboard_coo.png", dpi=110); plt.close(fig)

# CEO
fig = frame("CEO - annualised savings, footprint, cost-to-serve, risk")
tiles(fig, [("Annual saving vs baseline", f"PKR {REC.annualised_saving_vs_baseline:,.0f}"),
            ("Saving %", f"{REC.annualised_saving_vs_baseline / BASE.annualised_total_cost_incl_penalty:.1%}"),
            ("DC footprint", f"{int(BASE.n_open_dcs)} -> {int(REC.n_open_dcs)}"), ("Cost-to-serve PKR/pouch", f"{BASE.cost_per_unit_served:.2f} -> {REC.cost_per_unit_served:.2f}"),
            ("Fixed DC exposure PKR/yr", f"{BASE.dc_fixed / 2:,.0f} -> {REC.dc_fixed / 2:,.0f}"), ("Capex", "not modelled")])
comps = ["primary_freight", "handling", "secondary_freight", "dc_fixed", "copack_contract", "inventory_holding", "lost_sales_penalty"]
ax = fig.add_axes([0.05, 0.40, 0.42, 0.33]); import numpy as np
x = np.arange(len(comps)); ax.bar(x - 0.2, [BASE[c] / 2 for c in comps], 0.4, color=GREY, label="Baseline")
ax.bar(x + 0.2, [REC[c] / 2 for c in comps], 0.4, color=NAVY, label="Recommended"); ax.set_xticks(x, comps, rotation=40, fontsize=8)
ax.set_title("Annual cost excluding production (PKR)"); ax.legend(fontsize=8)
ax = fig.add_axes([0.58, 0.40, 0.38, 0.33])
a = sn.pivot(index="assumption", columns="level", values="annual_saving_of_recommended_vs_baseline")
base_s = REC.annualised_saving_vs_baseline
for i, (k, r) in enumerate(a.iterrows()):
    ax.barh(i, r["high"] - base_s, left=base_s, color=NAVY); ax.barh(i, r["low"] - base_s, left=base_s, color=GREY)
ax.axvline(base_s, color="k"); ax.set_yticks(range(len(a)), a.index, fontsize=8); ax.set_title("Sensitivity: annual saving (PKR), low=grey high=navy")
fig.text(0.05, 0.25, f"Insight: closing three of six regional DCs (keep KHI, FSD, MUX) saves about PKR {base_s:,.0f}/yr ({base_s / BASE.annualised_total_cost_incl_penalty:.1%}) "
         "in the model, with every zone inside its service window.\nThe saving rests on DC cost being avoidable; if avoidable cost per DC is below ~20% of the assumption, keep 4-5 DCs.", fontsize=11)
fig.text(0.05, 0.14, "Recommendation: run a 6-month pilot consolidating PEW, ISB and LHR flows after confirming avoidable 3PL cost and FSD capacity;\n"
         "keep a KHI back-up site (Karachi is unreachable from other DCs within 2 days); do not sign the co-packer retainer unless demand grows ~30%.",
         fontsize=11, fontweight="bold")
fig.savefig(OUTD / "dashboard_ceo.png", dpi=110); plt.close(fig)
print("saved dashboards/*.png")
