"""Build excel/Distribution_Network_Analytics.xlsx (data, auditable formulas, Solver model, three dashboards).
Run after run_analysis.py:  python src/build_workbook.py   then recalc / open in desktop Excel.
Native Excel slicers and Power Query connections cannot be written by openpyxl: dropdown filter cells are used
instead, and Power Query steps are given in excel/PowerQuery_M_scripts.txt.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
import config as C

X = C.ROOT / "excel"; X.mkdir(exist_ok=True)
F = "Arial"
H = Font(name=F, bold=True, color="FFFFFF"); HF = PatternFill("solid", fgColor="1F3864")
B = Font(name=F); BOLD = Font(name=F, bold=True); BLUE = Font(name=F, color="0000FF"); GREEN = Font(name=F, color="008000")
TITLE = Font(name=F, bold=True, size=14); WARN = Font(name=F, italic=True, color="C00000", size=9)
YEL = PatternFill("solid", fgColor="FFFF00"); TILE = PatternFill("solid", fgColor="DDEBF7")
thin = Side(style="thin", color="999999"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
PKR = '#,##0;(#,##0);-'; PKR2 = '#,##0.00;(#,##0.00);-'; PCT = '0.0%;(0.0%);-'

wb = Workbook(); wb.remove(wb.active)


def data_sheet(name, df, table=True):
    ws = wb.create_sheet(name)
    ws.append(list(df.columns))
    for r in df.itertuples(index=False):
        ws.append([None if (isinstance(v, float) and pd.isna(v)) else v for v in r])
    for c in ws[1]:
        c.font = H; c.fill = HF
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.font = B
    for i, col in enumerate(df.columns, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(28, max(10, len(str(col)) + 2))
    if table:
        t = Table(displayName="t_" + name, ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleLight9", showRowStripes=True); ws.add_table(t)
    ws.freeze_panes = "A2"
    return ws


def col(df, name):
    return get_column_letter(list(df.columns).index(name) + 1)


def rng(sheet, df, name):
    c = col(df, name); return f"{sheet}!${c}$2:${c}${len(df) + 1}"


def banner(ws, title, sub=None):
    ws["A1"] = title; ws["A1"].font = TITLE
    ws["A2"] = C.DISCLAIMER; ws["A2"].font = WARN
    if sub:
        ws["A3"] = sub; ws["A3"].font = Font(name=F, italic=True, size=9)


D = {n: pd.read_csv(C.DATA / f"{n}.csv") for n in ["nodes", "demand_monthly", "supply", "lanes_and_distances", "freight_rates", "dc_costs",
                                                   "inventory_params", "constraints", "scenarios", "shipments"]}
O = {n: pd.read_csv(C.OUT / f"{n}.csv") for n in ["model_comparison", "network_flows_fact", "scenario_results", "sensitivity_top5",
                                                  "utilisation_monthly", "enumeration_all_configurations", "hand_check_path_costs",
                                                  "hand_check_solution", "validation_report", "reversal_scan"]}
sh = D["shipments"].copy()
sh["month"] = pd.to_datetime(sh.order_date).dt.to_period("M").astype(str)
sh["late_flag"] = (sh.on_time == 0).astype(int); sh["short_flag"] = (sh.in_full == 0).astype(int)
sh["min_charge_flag"] = ((sh.echelon == "secondary") & (sh.freight_pkr <= 25.0 * 1.2) & (sh.shipped_qty_pouches > 0)).astype(int)
sh["tonne_km"] = sh.tonnes * sh.road_km
D["shipments"] = sh

# ------------------------------------------------------------------ About
ws = wb.create_sheet("About")
banner(ws, "MGT-353 Milestone 3 - Distribution Network Optimisation", f"{C.COMPANY} | {C.PRODUCT}")
rows = [("Contents", ""), ("Dash_DistributionMgr", "Distribution Manager dashboard (lane cost, cost/tonne-km, OTIF, exceptions)"),
        ("Dash_COO", "COO dashboard (plant/DC utilisation, flows, bottlenecks, scenarios)"),
        ("Dash_CEO", "CEO dashboard (annualised savings, footprint, cost-to-serve, risk)"),
        ("Baseline_Calc", "Auditable Excel formulas re-computing the as-is cost from the flow table; reconciled with Python"),
        ("Solver_LP", "Small transportation LP laid out for Excel Solver (Simplex LP) - the Step 8 hand-check instance"),
        ("Reconciliation", "Excel formula results vs Python outputs"),
        ("Data sheets", "nodes ... shipments = generated CSVs; Flows, Model_Comparison, Scenarios_Out, Sensitivity, Utilisation, Enumeration, Validation = Python outputs"),
        ("", ""), ("Legend", ""), ("Blue text", "hard-coded input / lever you may edit"), ("Yellow fill", "filter cell or key assumption (dropdown)"),
        ("Black text", "formula"), ("", ""),
        ("Slicers", "openpyxl cannot write native slicers. Dashboards use dropdown filter cells driving SUMIFS. To add native slicers: Insert > PivotTable from t_shipments, then PivotTable Analyze > Insert Slicer (echelon, destination, month)."),
        ("Power Query", "Data import/merge steps are in excel/PowerQuery_M_scripts.txt (paste into Data > Get Data > Blank Query > Advanced Editor)."),
        ("Units", "Quantities in pouches (18 g); 288 pouches = 1 carton (BOM v1.0); costs in PKR; horizon Jul-2024 to Jun-2026 (24 months)")]
for i, (a, b) in enumerate(rows, 5):
    ws.cell(i, 1, a).font = BOLD; ws.cell(i, 2, b).font = B
ws["A15"].font = BLUE; ws["A16"].fill = YEL
ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 120

# ------------------------------------------------------------------ data sheets
names = {"nodes": "Nodes", "demand_monthly": "Demand", "supply": "Supply", "lanes_and_distances": "Lanes", "freight_rates": "Freight",
         "dc_costs": "DC_Costs", "inventory_params": "Inventory", "constraints": "Constraints", "scenarios": "Scenarios", "shipments": "Shipments"}
for k, n in names.items():
    data_sheet(n, D[k])
outn = {"network_flows_fact": "Flows", "model_comparison": "Model_Comparison", "scenario_results": "Scenarios_Out", "sensitivity_top5": "Sensitivity",
        "reversal_scan": "Reversal_Scan", "utilisation_monthly": "Utilisation", "enumeration_all_configurations": "Enumeration", "validation_report": "Validation"}
for k, n in outn.items():
    data_sheet(n, O[k])
fl, ln, fr, sp, dcc, dm, mc, ut, sc = O["network_flows_fact"], D["lanes_and_distances"], D["freight_rates"], D["supply"], D["dc_costs"], D["demand_monthly"], O["model_comparison"], O["utilisation_monthly"], O["scenario_results"]

# ------------------------------------------------------------------ Baseline_Calc (auditable)
ws = wb.create_sheet("Baseline_Calc"); banner(ws, "As-is baseline re-computed with Excel formulas (24 months)",
                                              "Rule: each zone served by its M2 regional DC; HUB only; pro-rata rationing above HUB capacity. Served quantities read from Flows (model = Baseline).")
hdr = ["Zone", "Home DC", "Demand (pouches)", "Served (pouches)", "Unmet", "Secondary lane", "Road km", "Sec. PKR/unit", "Primary lane",
       "Prim. PKR/unit", "Handling PKR/unit", "Prod. PKR/unit", "Production PKR", "Primary freight PKR", "Handling PKR", "Secondary freight PKR"]
for j, h in enumerate(hdr, 1):
    c = ws.cell(5, j, h); c.font = H; c.fill = HF; c.alignment = Alignment(wrap_text=True)
BL = "Baseline (as-is rule)"
ws["R5"] = "Model filter"; ws["R5"].font = BOLD; ws["S5"] = BL; ws["S5"].font = BLUE
zones = list(C.ZONES)
for i, z in enumerate(zones, 6):
    ws.cell(i, 1, z).font = BLUE; ws.cell(i, 2, C.ZONES[z][3]).font = BLUE
    ws.cell(i, 3, f'=SUMIFS({rng("Demand", dm, "unconstrained_demand")},{rng("Demand", dm, "zone_id")},A{i})')
    ws.cell(i, 4, f'=SUMIFS({rng("Flows", fl, "qty")},{rng("Flows", fl, "model")},$S$5,{rng("Flows", fl, "echelon")},"secondary",{rng("Flows", fl, "destination")},A{i})')
    ws.cell(i, 5, f"=C{i}-D{i}")
    ws.cell(i, 6, f'="S-"&B{i}&"-"&A{i}')
    ws.cell(i, 7, f'=INDEX({rng("Lanes", ln, "road_km")},MATCH(F{i},{rng("Lanes", ln, "lane_id")},0))')
    ws.cell(i, 8, f'=INDEX({rng("Freight", fr, "pkr_per_unit")},MATCH(F{i},{rng("Freight", fr, "lane_id")},0))+INDEX({rng("Freight", fr, "pkr_per_unit_km")},MATCH(F{i},{rng("Freight", fr, "lane_id")},0))*G{i}')
    ws.cell(i, 9, f'="P-HUB-"&B{i}')
    ws.cell(i, 10, f'=INDEX({rng("Freight", fr, "pkr_per_unit")},MATCH(I{i},{rng("Freight", fr, "lane_id")},0))+INDEX({rng("Freight", fr, "pkr_per_unit_km")},MATCH(I{i},{rng("Freight", fr, "lane_id")},0))*INDEX({rng("Lanes", ln, "road_km")},MATCH(I{i},{rng("Lanes", ln, "lane_id")},0))')
    ws.cell(i, 11, f'=INDEX({rng("DC_Costs", dcc, "handling_pkr_per_unit")},MATCH(B{i},{rng("DC_Costs", dcc, "dc_id")},0))')
    ws.cell(i, 12, f'=INDEX({rng("Supply", sp, "variable_cost_pkr_per_unit")},MATCH("HUB",{rng("Supply", sp, "plant_id")},0))')
    ws.cell(i, 13, f"=D{i}*L{i}"); ws.cell(i, 14, f"=D{i}*J{i}"); ws.cell(i, 15, f"=D{i}*K{i}"); ws.cell(i, 16, f"=D{i}*H{i}")
    for j in range(3, 17):
        ws.cell(i, j).font = B
        ws.cell(i, j).number_format = PKR if j not in (8, 10, 11, 12) else '0.0000'
    ws.cell(i, 7).number_format = '#,##0.0'
t = 6 + len(zones)
ws.cell(t, 1, "Total").font = BOLD
for j in [3, 4, 5, 13, 14, 15, 16]:
    L = get_column_letter(j); ws.cell(t, j, f"=SUM({L}6:{L}{t - 1})").font = BOLD; ws.cell(t, j).number_format = PKR
r0 = t + 2
items = [("DC fixed cost (6 DCs x 24 months)", f'=SUM({rng("DC_Costs", dcc, "fixed_monthly_pkr")})*24'),
         ("Inventory holding (pooled SS + cycle, from Python)", f"=INDEX(Model_Comparison!$A$2:$ZZ$5,1,MATCH(\"inventory_holding\",Model_Comparison!$A$1:$ZZ$1,0))"),
         ("Total landed cost", f"=M{t}+N{t}+O{t}+P{t}+B{r0}+B{r0 + 1}"),
         ("Lost-sale penalty PKR/pouch", C.LOST_SALE_PENALTY),
         ("Lost-sales penalty", f"=E{t}*B{r0 + 3}"),
         ("Total cost incl. penalty", f"=B{r0 + 2}+B{r0 + 4}")]
for k, (a, f) in enumerate(items):
    ws.cell(r0 + k, 1, a).font = BOLD; c = ws.cell(r0 + k, 2, f); c.number_format = PKR; c.font = BLUE if k == 3 else B
ws.cell(r0 + 3, 2).number_format = '0.0000'
ws.cell(r0 + 3, 3, "ASSUMED: M2 unit value 7.06 + M2 shortage cost 2.12 (range 8-12)").font = WARN
ws.cell(r0 + 1, 3, "Square-root pooling not expressible simply in cells; linked from Python output").font = WARN
for j, w in enumerate([10, 9, 14, 14, 11, 14, 9, 11, 12, 11, 11, 11, 14, 14, 13, 14], 1):
    ws.column_dimensions[get_column_letter(j)].width = w
ws.column_dimensions["A"].width = 44; ws.column_dimensions["B"].width = 16
BC = dict(prod=f"Baseline_Calc!M{t}", prim=f"Baseline_Calc!N{t}", hand=f"Baseline_Calc!O{t}", sec=f"Baseline_Calc!P{t}",
          fixed=f"Baseline_Calc!B{r0}", total=f"Baseline_Calc!B{r0 + 5}", unmet=f"Baseline_Calc!E{t}")

# ------------------------------------------------------------------ Solver_LP
hc, hs = O["hand_check_path_costs"], O["hand_check_solution"]
ws = wb.create_sheet("Solver_LP"); banner(ws, "Transportation LP for Excel Solver - Step 8 hand-check instance",
                                          "Data > Solver: Objective $H$20 (Min); By changing $G$7:$G$11,$C$15:$C$17; Constraints: $G$7:$G$11>=0, $C$15:$C$17>=0, $E$15:$E$17=$D$15:$D$17, $C$21<=$C$22; Method: Simplex LP.")
for j, h in enumerate(["Zone", "DC", "Production", "Primary", "Handling", "Secondary", "Flow (decision)", "Path cost", "Cost"], 1):
    c = ws.cell(6, j, h); c.font = H; c.fill = HF
sol = {(r.zone, r.dc): r.pulp_alloc for r in hs.itertuples()}
for i, r in enumerate(hc.itertuples(), 7):
    for j, v in enumerate([r.zone, r.dc, r.production, r.primary, r.handling, r.secondary], 1):
        c = ws.cell(i, j, v); c.font = BLUE if j > 2 else B; c.number_format = '0.0000'
    c = ws.cell(i, 7, round(sol.get((r.zone, r.dc), 0.0), 4)); c.fill = YEL; c.number_format = '#,##0'
    ws.cell(i, 8, f"=C{i}+D{i}+E{i}+F{i}").number_format = '0.0000'
    ws.cell(i, 9, f"=G{i}*H{i}").number_format = PKR2
last = 6 + len(hc)
for j, h in enumerate(["Zone", "", "Unmet (decision)", "Demand", "Served + unmet"], 1):
    c = ws.cell(14, j, h); c.font = H; c.fill = HF
dem = hc.groupby("zone").demand.first()
for i, z in enumerate(dem.index, 15):
    ws.cell(i, 1, z); uv = float(hs.set_index("zone").hand_unmet.get(z, 0))
    c = ws.cell(i, 3, uv); c.fill = YEL; c.number_format = '#,##0'
    ws.cell(i, 4, int(dem[z])).font = BLUE
    ws.cell(i, 5, f'=SUMIFS($G$7:$G${last},$A$7:$A${last},A{i})+C{i}').number_format = '#,##0'
ws["A19"] = "Penalty PKR/pouch"; ws["C19"] = C.LOST_SALE_PENALTY; ws["C19"].font = BLUE
ws["A20"] = "Objective (PKR)"; ws["A20"].font = BOLD
ws["H20"] = f"=SUM(I7:I{last})+SUM(C15:C17)*C19"; ws["H20"].number_format = PKR2; ws["H20"].font = BOLD
ws["A21"] = "HUB dispatch (sum of flows)"; ws["C21"] = f"=SUM(G7:G{last})"
ws["A22"] = "HUB capacity (instance)"; ws["C22"] = 20000; ws["C22"].font = BLUE
ws["A24"] = "Pre-filled with the PuLP solution; re-run Solver to confirm the same objective as outputs/hand_check.md."
ws.column_dimensions["A"].width = 28

# ------------------------------------------------------------------ Reconciliation
ws = wb.create_sheet("Reconciliation"); banner(ws, "Excel formulas vs Python outputs (baseline)")
for j, h in enumerate(["Item", "Excel formula", "Python output", "Difference"], 1):
    c = ws.cell(5, j, h); c.font = H; c.fill = HF
pairs = [("Production PKR", BC["prod"], "production"), ("Primary freight PKR", BC["prim"], "primary_freight"),
         ("Handling PKR", BC["hand"], "handling"), ("Secondary freight PKR", BC["sec"], "secondary_freight"),
         ("DC fixed PKR", BC["fixed"], "dc_fixed"), ("Lost-sales units", BC["unmet"], "lost_sales_units"),
         ("Total cost incl. penalty", BC["total"], "total_cost_incl_penalty")]
for i, (a, e, p) in enumerate(pairs, 6):
    ws.cell(i, 1, a); ws.cell(i, 2, f"={e}").font = GREEN
    ws.cell(i, 3, f'=INDEX(Model_Comparison!$A$2:$ZZ$2,1,MATCH("{p}",Model_Comparison!$A$1:$ZZ$1,0))').font = GREEN
    ws.cell(i, 4, f"=B{i}-C{i}")
    for j in (2, 3, 4):
        ws.cell(i, j).number_format = PKR2
ws.column_dimensions["A"].width = 28
for c in "BCD":
    ws.column_dimensions[c].width = 20

# ------------------------------------------------------------------ dashboards helpers
S = "Shipments"


def srng(n):
    return rng(S, sh, n)


def tile(ws, r, c, label, formula, fmt):
    ws.cell(r, c, label).font = Font(name=F, size=9, bold=True); ws.cell(r, c).fill = TILE
    v = ws.cell(r + 1, c, formula); v.font = Font(name=F, size=14, bold=True); v.number_format = fmt; v.fill = TILE
    ws.cell(r, c).border = BOX; v.border = BOX


def fix_chart(ch, title, ytitle=None):
    ch.title = title; ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False; ch.legend.position = "b"
    ch.x_axis.delete = False; ch.y_axis.delete = False
    if ytitle:
        ch.y_axis.title = ytitle
    ch.height = 7.5; ch.width = 16


def header_row(ws, r, c, labels):
    for j, h in enumerate(labels):
        x = ws.cell(r, c + j, h); x.font = H; x.fill = HF; x.alignment = Alignment(wrap_text=True)


months = sorted(sh.month.unique())

# ------------------------------------------------------------------ Distribution Manager
ws = wb.create_sheet("Dash_DistributionMgr", 1)
banner(ws, "Distribution Manager - lanes, cost per tonne-km, OTIF and exceptions (as-is synthetic operations, 24 months)")
ws["A4"] = "Filter: echelon"; ws["B4"] = "secondary"; ws["D4"] = "Filter: month (All or YYYY-MM)"; ws["F4"] = "All"
for a in ("B4", "F4"):
    ws[a].fill = YEL; ws[a].font = BLUE
for a in ("A4", "D4"):
    ws[a].font = BOLD
dv1 = DataValidation(type="list", formula1='"primary,secondary"'); ws.add_data_validation(dv1); dv1.add("B4")
ws["Z1"] = "All"
for i, m in enumerate(months, 2):
    ws.cell(i, 26, m)
dv2 = DataValidation(type="list", formula1=f"=$Z$1:$Z${len(months) + 1}"); ws.add_data_validation(dv2); dv2.add("F4")
ws["Y1"] = "month criterion"; ws["Y2"] = '=IF($F$4="All","*",$F$4)'
crit = f'{srng("echelon")},$B$4,{srng("month")},$Y$2'
tile(ws, 6, 1, "Shipments", f"=COUNTIFS({crit})", "#,##0")
tile(ws, 6, 3, "Pouches shipped", f"=SUMIFS({srng('shipped_qty_pouches')},{crit})", "#,##0")
tile(ws, 6, 5, "Freight PKR", f"=SUMIFS({srng('freight_pkr')},{crit})", PKR)
tile(ws, 6, 7, "PKR / tonne-km", f"=IFERROR(E7/SUMIFS({srng('tonne_km')},{crit}),0)", '0.00')
tile(ws, 6, 9, "On-time %", f"=IFERROR(SUMIFS({srng('on_time')},{crit})/COUNTIFS({crit},{srng('on_time')},\"<>\"),0)", PCT)
tile(ws, 6, 11, "OTIF %", f"=IFERROR(SUMIFS({srng('otif')},{crit})/COUNTIFS({crit},{srng('otif')},\"<>\"),0)", PCT)
tile(ws, 6, 13, "Damage rate", f"=IFERROR(SUMIFS({srng('damaged_pouches')},{crit})/C7,0)", '0.00%')
ws["A9"] = "By destination (lane view)"; ws["A9"].font = BOLD
header_row(ws, 10, 1, ["Destination", "Shipments", "Pouches", "Freight PKR", "PKR/pouch", "PKR/tonne-km", "On-time %", "OTIF %", "Late", "Short", "Min-charge lines"])
dests = sorted(sh.destination.unique(), key=lambda x: (x[0] != "Z", x))
for i, d in enumerate(dests, 11):
    cr = f'{crit},{srng("destination")},$A{i}'
    ws.cell(i, 1, d)
    ws.cell(i, 2, f"=COUNTIFS({cr})").number_format = "#,##0"
    ws.cell(i, 3, f"=SUMIFS({srng('shipped_qty_pouches')},{cr})").number_format = "#,##0"
    ws.cell(i, 4, f"=SUMIFS({srng('freight_pkr')},{cr})").number_format = PKR
    ws.cell(i, 5, f"=IFERROR(D{i}/C{i},0)").number_format = '0.000'
    ws.cell(i, 6, f"=IFERROR(D{i}/SUMIFS({srng('tonne_km')},{cr}),0)").number_format = '0.00'
    ws.cell(i, 7, f"=IFERROR(SUMIFS({srng('on_time')},{cr})/COUNTIFS({cr},{srng('on_time')},\"<>\"),0)").number_format = PCT
    ws.cell(i, 8, f"=IFERROR(SUMIFS({srng('otif')},{cr})/COUNTIFS({cr},{srng('otif')},\"<>\"),0)").number_format = PCT
    ws.cell(i, 9, f"=SUMIFS({srng('late_flag')},{cr})"); ws.cell(i, 10, f"=SUMIFS({srng('short_flag')},{cr})")
    ws.cell(i, 11, f"=SUMIFS({srng('min_charge_flag')},{cr})")
endd = 10 + len(dests)
ch = BarChart(); ch.add_data(Reference(ws, min_col=8, min_row=10, max_row=endd), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=11, max_row=endd)); fix_chart(ch, "OTIF % by destination (filtered)"); ws.add_chart(ch, "M9")
# monthly trend helper (secondary)
r = endd + 3; ws.cell(r - 1, 1, "Monthly trend (selected echelon, all months)").font = BOLD
header_row(ws, r, 1, ["Month", "Pouches", "OTIF %", "PKR/tonne-km"])
for i, m in enumerate(months, r + 1):
    cr = f'{srng("echelon")},$B$4,{srng("month")},A{i}'
    ws.cell(i, 1, m)
    ws.cell(i, 2, f"=SUMIFS({srng('shipped_qty_pouches')},{cr})").number_format = "#,##0"
    ws.cell(i, 3, f"=IFERROR(SUMIFS({srng('otif')},{cr})/COUNTIFS({cr},{srng('otif')},\"<>\"),0)").number_format = PCT
    ws.cell(i, 4, f"=IFERROR(SUMIFS({srng('freight_pkr')},{cr})/SUMIFS({srng('tonne_km')},{cr}),0)").number_format = '0.00'
lc = LineChart(); lc.add_data(Reference(ws, min_col=3, min_row=r, max_row=r + len(months)), titles_from_data=True)
lc.set_categories(Reference(ws, min_col=1, min_row=r + 1, max_row=r + len(months))); fix_chart(lc, "OTIF % trend"); ws.add_chart(lc, f"F{r}")
ws.cell(r + len(months) + 2, 1, "Insight: secondary lanes are on time ~99% but only ~65% OTIF - the gap is in-full failures caused by upstream "
        "shortages (M2 stockouts / HUB capacity), not transport. Primary lanes are on time ~50% against M2 promised dates.").font = B
ws.cell(r + len(months) + 3, 1, "Recommendation: fix in-full at source (capacity/inventory policy) before buying faster transport; renegotiate primary "
        "promise dates to M2 actual lead times (~3.5 days) and track min-charge lines on small Karachi drops.").font = BOLD
for c in "ABCDEFGHIJK":
    ws.column_dimensions[c].width = 13

# ------------------------------------------------------------------ COO
ws = wb.create_sheet("Dash_COO", 2)
banner(ws, "COO - plant/DC utilisation, network flows, bottlenecks and disruption scenarios (modelled, 24 months)")
ws["A4"] = "Plan"; ws["B4"] = "MILP: optimised DCs and co-packer decision"; ws["B4"].fill = YEL; ws["B4"].font = BLUE; ws["A4"].font = BOLD
plans = list(mc.model)
for i, p in enumerate(plans, 2):
    ws.cell(i, 26, p)
dv = DataValidation(type="list", formula1=f"=$Z$2:$Z${len(plans) + 1}"); ws.add_data_validation(dv); dv.add("B4")


def mcv(field):
    return f'=INDEX(Model_Comparison!$A$2:$ZZ${len(mc) + 1},MATCH($B$4,{rng("Model_Comparison", mc, "model")},0),MATCH("{field}",Model_Comparison!$A$1:$ZZ$1,0))'


tile(ws, 6, 1, "Total landed cost PKR (24m)", mcv("total_landed_cost"), PKR)
tile(ws, 6, 3, "Units served", mcv("served_units"), "#,##0")
tile(ws, 6, 5, "Fill rate (capacity)", mcv("fill_rate"), PCT)
tile(ws, 6, 7, "Open DCs", mcv("open_dcs"), "@")
tile(ws, 6, 9, "Cost / unit served", mcv("cost_per_unit_served"), '0.000')
tile(ws, 6, 11, "Avg secondary lead (days)", mcv("avg_secondary_lead_days"), '0.00')
ws["A9"] = "Node utilisation (selected plan)"; ws["A9"].font = BOLD
header_row(ws, 10, 1, ["Node", "Throughput 24m", "Avg utilisation", "Peak utilisation", "Capacity / month"])
nodes = ["HUB", "CPL"] + list(C.DCS)
for i, n in enumerate(nodes, 11):
    cr = f'{rng("Utilisation", ut, "model")},$B$4,{rng("Utilisation", ut, "node")},A{i}'
    ws.cell(i, 1, n)
    ws.cell(i, 2, f"=SUMIFS({rng('Utilisation', ut, 'throughput')},{cr})").number_format = "#,##0"
    ws.cell(i, 3, f"=IFERROR(B{i}/SUMIFS({rng('Utilisation', ut, 'capacity')},{cr}),0)").number_format = PCT
    ws.cell(i, 4, f"=IFERROR(_xlfn.MAXIFS({rng('Utilisation', ut, 'utilisation')},{cr}),0)").number_format = PCT
    ws.cell(i, 5, f"=IFERROR(_xlfn.MAXIFS({rng('Utilisation', ut, 'capacity')},{cr}),0)").number_format = "#,##0"
en = 10 + len(nodes)
ch = BarChart(); ch.add_data(Reference(ws, min_col=3, min_row=10, max_col=4, max_row=en), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=11, max_row=en)); fix_chart(ch, "Utilisation by node (bottlenecks near 100%)"); ws.add_chart(ch, "H9")
r = en + 3; ws.cell(r - 1, 1, "Disruption scenarios (annual cost incl. lost-sales penalty, PKR)").font = BOLD
header_row(ws, r, 1, ["Scenario", "Baseline", "Recommended design", "Re-optimised MILP", "Fill (recommended)", "Re-optimised DCs"])
scen = sc.scenario_id.unique()
for i, s in enumerate(scen, r + 1):
    ws.cell(i, 1, sc[sc.scenario_id == s].scenario.iloc[0])
    for j, plan in enumerate(["Baseline (as-is rule)", "Recommended design, flows re-optimised", "Fully re-optimised MILP"], 2):
        row = sc[(sc.scenario_id == s) & (sc.plan == plan)].iloc[0]
        ws.cell(i, j, row.total_cost_incl_penalty / 2 if row.status == "Optimal" else "INFEASIBLE").number_format = PKR
    rr = sc[(sc.scenario_id == s) & (sc.plan == "Recommended design, flows re-optimised")].iloc[0]
    ws.cell(i, 5, rr.fill_rate if rr.status == "Optimal" else "n/a").number_format = PCT
    ro = sc[(sc.scenario_id == s) & (sc.plan == "Fully re-optimised MILP")].iloc[0]
    ws.cell(i, 6, ro.open_dcs if ro.status == "Optimal" else "INFEASIBLE")
ws.cell(r + len(scen) + 1, 1, "Values: Python scenario outputs / 2 (annualised); see Scenarios_Out sheet.").font = WARN
ws.cell(r + len(scen) + 3, 1, "Insight: HUB runs at ~96% average and hits 100% in peak months, so lost sales come from plant capacity, not DCs. "
        "In the 3-DC design FSD averages ~86% and peaks ~90% of assumed throughput capacity - the new bottleneck. Losing FSD makes the fixed 3-DC design infeasible "
        "(Lahore/Islamabad out of the 2-day window); losing KHI is infeasible for every design.").font = B
ws.cell(r + len(scen) + 4, 1, "Recommendation: keep a contingency agreement for an ISB or LHR 3PL bay (re-optimised fallback KHI+ISB+MUX), "
        "plan 2nd-shift/overflow capacity for FSD, and add a Karachi back-up site before closing any DC.").font = BOLD
for c in "ABCDEF":
    ws.column_dimensions[c].width = 22

# ------------------------------------------------------------------ CEO
ws = wb.create_sheet("Dash_CEO", 3)
banner(ws, "CEO - annualised savings, network footprint, cost-to-serve and scenario resilience")
base = mc.iloc[0]; rec = mc[mc.model.str.startswith("MILP")].iloc[0]
ri = mc.index[mc.model.str.startswith("MILP")][0] + 2
ws["A4"] = "Recommended plan row in Model_Comparison"; ws["B4"] = ri; ws["B4"].font = BLUE


def mref(field, row):
    return f'INDEX(Model_Comparison!$A$1:$ZZ${len(mc) + 1},{row},MATCH("{field}",Model_Comparison!$A$1:$ZZ$1,0))'


tile(ws, 6, 1, "Annualised saving vs baseline PKR", f"=({mref('total_cost_incl_penalty', 2)}-{mref('total_cost_incl_penalty', '$B$4')})/2", PKR)
tile(ws, 6, 3, "Saving %", f"=IFERROR(A7/({mref('total_cost_incl_penalty', 2)}/2),0)", PCT)
tile(ws, 6, 5, "DCs: as-is -> recommended", f'={mref("n_open_dcs", 2)}&" -> "&{mref("n_open_dcs", "$B$4")}', "@")
tile(ws, 6, 7, "Cost-to-serve PKR/pouch (rec.)", f"={mref('cost_per_unit_served', '$B$4')}", '0.000')
tile(ws, 6, 9, "Annual DC fixed exposure PKR (rec.)", f"={mref('dc_fixed', '$B$4')}/2", PKR)
tile(ws, 6, 11, "Capex", "Not modelled", "@")
ws["A9"] = "Cost-to-serve breakdown, annual PKR"; ws["A9"].font = BOLD
header_row(ws, 10, 1, ["Component", "Baseline", "Recommended"])
comps = ["production", "primary_freight", "handling", "secondary_freight", "dc_fixed", "copack_contract", "inventory_holding", "lost_sales_penalty"]
for i, cpt in enumerate(comps, 11):
    ws.cell(i, 1, cpt)
    ws.cell(i, 2, f"={mref(cpt, 2)}/2").number_format = PKR
    ws.cell(i, 3, f"={mref(cpt, '$B$4')}/2").number_format = PKR
ch = BarChart(); ch.add_data(Reference(ws, min_col=2, min_row=10, max_col=3, max_row=10 + len(comps)), titles_from_data=True)
ch.set_categories(Reference(ws, min_col=1, min_row=11, max_row=10 + len(comps))); fix_chart(ch, "Annual cost by component (PKR)"); ws.add_chart(ch, "E9")
sn = O["sensitivity_top5"]; r = 12 + len(comps) + 8
ws.cell(r - 1, 1, "Top-five assumption sensitivity: annual saving of recommended design vs baseline (PKR)").font = BOLD
header_row(ws, r, 1, ["Assumption", "Low", "High", "Design changes at low/high?"])
for i, a in enumerate(sn.assumption.unique(), r + 1):
    lo = sn[(sn.assumption == a) & (sn.level == "low")].iloc[0]; hi = sn[(sn.assumption == a) & (sn.level == "high")].iloc[0]
    ws.cell(i, 1, a); ws.cell(i, 2, lo.annual_saving_of_recommended_vs_baseline).number_format = PKR
    ws.cell(i, 3, hi.annual_saving_of_recommended_vs_baseline).number_format = PKR
    ws.cell(i, 4, f"{'yes -> ' + lo.reopt_open_dcs + (' + co-packer' if lo.reopt_copacker else '') if lo.design_changes else 'no'} / "
                  f"{'yes -> ' + hi.reopt_open_dcs + (' + co-packer' if hi.reopt_copacker else '') if hi.design_changes else 'no'}")
ws.cell(r + 7, 1, "Values from Sensitivity sheet (Python). Savings exist in every tested case; the exact Punjab DC choice is the fragile part.").font = WARN
ws.cell(r + 9, 1, "Insight: consolidating six regional DCs to three (KHI, FSD, MUX) cuts modelled cost by about 4% a year at unchanged capacity fill "
        "and all zones inside the service window. The saving depends on DC cost being genuinely avoidable.").font = B
ws.cell(r + 10, 1, "Recommendation: approve a 6-month pilot closing PEW and ISB volume into FSD/MUX only after verifying avoidable 3PL cost; "
        "do not sign the co-packer at the assumed PKR 60k/month retainer unless demand grows ~30%.").font = BOLD
for c in "ABCD":
    ws.column_dimensions[c].width = 30

for w in wb.worksheets:
    if w.title.startswith("Dash"):
        w.sheet_properties.tabColor = "1F3864"
wb.save(X / "Distribution_Network_Analytics.xlsx")
print("saved", X / "Distribution_Network_Analytics.xlsx")

# ------------------------------------------------------------------ Power Query M scripts (text, honest: not embedded)
pq = f"""// Power Query M scripts - MGT-353 Milestone 3. {C.DISCLAIMER}
// Usage: Data > Get Data > From Other Sources > Blank Query > Advanced Editor; paste one block per query; change FolderPath.
// Load fact tables (Shipments, Demand) to the Data Model only; dimension tables to the Data Model; create relationships in Data > Relationships.

let FolderPath = "C:\\\\MGT353_M3\\\\data\\\\" in FolderPath   // query name: FolderPath

// Query: Shipments (fact, grain = one shipment/order line)
let
    Source = Csv.Document(File.Contents(FolderPath & "shipments.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {{{{"order_date", type date}}, {{"dispatch_date", type date}}, {{"promised_date", type date}},
        {{"delivered_date", type date}}, {{"ordered_qty_pouches", Int64.Type}}, {{"shipped_qty_pouches", Int64.Type}}, {{"road_km", type number}},
        {{"freight_pkr", Currency.Type}}, {{"damaged_pouches", Int64.Type}}, {{"tonnes", type number}}, {{"on_time", type number}}, {{"otif", type number}}}}),
    // keep open shipments (blank delivered_date): they are deliberate open cases, not errors
    AddMonth = Table.AddColumn(Typed, "month", each Date.ToText([order_date], "yyyy-MM"), type text)
in AddMonth

// Query: Lanes (dimension, grain = lane_id)  - merge Freight onto Lanes 1:1 (no volume inflation)
let
    L = Table.TransformColumnTypes(Table.PromoteHeaders(Csv.Document(File.Contents(FolderPath & "lanes_and_distances.csv"),[Delimiter=","])),
        {{{{"road_km", type number}}, {{"lead_time_days", Int64.Type}}, {{"feasible", Int64.Type}}}}),
    Fr = Table.PromoteHeaders(Csv.Document(File.Contents(FolderPath & "freight_rates.csv"),[Delimiter=","])),
    M = Table.NestedJoin(L, {{"lane_id"}}, Fr, {{"lane_id"}}, "fr", JoinKind.LeftOuter),
    X = Table.ExpandTableColumn(M, "fr", {{"pkr_per_unit", "pkr_per_unit_km", "min_charge_pkr"}})
in X

// Query: Demand (fact, grain = month x zone); Nodes, DC_Costs, Supply, Inventory: same pattern as Lanes.
// Relationships (Data Model): Shipments[lane_id] -> Lanes[lane_id] (many-to-one); Shipments[destination] -> Nodes[node_id];
// Demand[zone_id] -> Nodes[node_id]; Lanes[origin] -> Nodes[node_id] (inactive). Never merge Demand into Shipments row-wise
// (one zone-month demand row matches many shipments and would be counted many times) - aggregate first, then compare.
"""
(X / "PowerQuery_M_scripts.txt").write_text(pq)
