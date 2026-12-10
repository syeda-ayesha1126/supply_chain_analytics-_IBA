"""Builds data_dictionary.csv and validation_report.md from the generated data. python -I build_docs.py <data_dir> <docs_dir>"""
import sys, os, re, pandas as pd
D, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
GRAIN = {"company_sites_departments": "site or department", "product_bom": "BOM v1.0 component line", "materials_machines": "material or machine",
         "equipment_material_links": "machine x spare/consumable", "supplier_master": "supplier", "fx_rates_daily": "date x currency", "contracts_price_agreements": "contract (supplier x material x 6-month cycle)",
         "pr_headers": "PR (department x week)", "rfq_events": "RFQ event", "supplier_bids": "supplier bid", "bid_evaluations": "bid evaluation (technical + commercial)",
         "sourcing_awards": "award", "po_headers": "PO (supplier x issue day)", "po_approval_history": "PO approval step", "shipments_asn": "ASN / shipment (PO x arrival day)",
         "grn_headers": "goods receipt (1 per shipment)", "ncr_cases": "non-conformance report", "supplier_communications": "NCR communication event", "capa_corrective_actions": "corrective action",
         "invoice_headers": "supplier invoice", "three_way_match_exceptions": "exception per invoice line", "payment_headers": "payment", "p2p_po_line_fact": "PO line (children pre-aggregated)","dim_plant": "plant/site", "dim_supplier": "supplier", "dim_material": "material (BOM v1.0 master)", "dim_bom_component": "BOM v1.0 component line",
         "dim_equipment": "machine", "bridge_equipment_material": "machine x spare/consumable", "dim_fx_daily": "date x currency", "contracts": "contract (supplier x material x 6-month cycle)",
         "rfq_header": "RFQ event", "rfq_bids": "supplier bid", "rfq_awards": "award", "pr_header": "PR (department x week)", "pr_lines": "PR line", "pr_approvals": "PR approval step",
         "po_header": "PO (supplier x issue day)", "po_lines": "PO line", "po_approvals": "PO approval step", "shipments": "shipment/delivery", "grn_lines": "GRN line (1..n per PO line)",
         "quality_inspections": "inspection per GRN line", "ncr": "non-conformance report", "capa": "corrective action", "invoice_header": "supplier invoice",
         "invoice_lines": "invoice line (1 per GRN line)", "credit_debit_notes": "credit/debit note", "payments": "payment", "payment_allocations": "payment x invoice line",
         "fact_po_line": "PO line (children pre-aggregated)", "validation_results": "validation check"}
DESC = [(r"_id$", "Identifier / key"), (r"_date$", "Date (YYYY-MM-DD)"), (r"_PKR$", "Amount in PKR"), (r"_doc$", "Amount in document currency"), (r"qty", "Quantity in material base UOM"),
        (r"^fx|fx_rate", "PKR per USD (1.0 for PKR documents)"), (r"pct", "Percentage as decimal"), (r"_flag$", "Y/N flag"), (r"days", "Days"), (r"provenance|source_tag", "Provenance tag"),
        (r"status", "Workflow status"), (r"narrative", "Free-text narrative (synthetic)"), (r"uom", "Unit of measure"), (r"bom_version", "BOM version (1.0 = approved Milestone 2 BOM)"),
        (r"demand_source", "CHILI_MILI (BOM-traced) / OTHER_CANDYLAND (ASSUMED) / CHILI_MILI_MRO / PLANT_MRO"), (r"count", "Count of child records")]
PROV = {"company_sites_departments": "REAL+INFERRED", "product_bom": "DERIVED (BOM v1.0)", "materials_machines": "ASSUMED (BOM v1.0)", "fx_rates_daily": "ASSUMED (anchored REAL)",
        "equipment_material_links": "ASSUMED (BOM v1.0)", "p2p_po_line_fact": "DERIVED", "dim_plant": "REAL+INFERRED", "dim_material": "ASSUMED (BOM v1.0)", "dim_bom_component": "DERIVED (BOM v1.0)", "dim_fx_daily": "ASSUMED (anchored REAL)",
        "bridge_equipment_material": "ASSUMED (BOM v1.0)", "fact_po_line": "DERIVED"}
rows = []
for f in sorted(os.listdir(D)):
    if not f.endswith(".csv"): continue
    t = f[:-4]; df = pd.read_csv(os.path.join(D, f), low_memory=False)
    for c in df.columns:
        desc = next((d for p, d in DESC if re.search(p, c)), "Attribute")
        ex = df[c].dropna().astype(str).head(1).tolist()
        rows.append(dict(table=t, grain=GRAIN.get(t, ""), field=c, dtype=str(df[c].dtype), description=desc, example=ex[0][:40] if ex else "",
                         null_pct=round(df[c].isna().mean() * 100, 1), provenance=PROV.get(t, "SYNTHETIC (seed 42)")))
dd = pd.DataFrame(rows); dd.to_csv(os.path.join(O, "data_dictionary.csv"), index=False)
v = pd.read_csv(os.path.join(D, "validation_results.csv"))
with open(os.path.join(O, "validation_report.md"), "w") as h:
    h.write(f"# Validation report - Chili Mili S2P (BOM v1.0)\n\nExecuted by `validate_s2p.py` on the generated data. Result: **{(v.result=='PASS').sum()} PASS / {(v.result=='FAIL').sum()} FAIL** of {len(v)} checks.\n\n")
    for a, g in v.groupby("area", sort=False):
        h.write(f"## {a}\n| Check | Result | Detail |\n|---|---|---|\n")
        for r in g.itertuples(): h.write(f"| {r.check} | {r.result} | {'' if pd.isna(r.detail) else r.detail} |\n")
        h.write("\n")
print(len(dd), "fields documented;", dd.table.nunique(), "tables")

# ---- KPI catalogue from analytics/kpi_results.csv ----
kp_path = os.path.join(os.path.dirname(D.rstrip("/")) or ".", "analytics", "kpi_results.csv")
if os.path.exists(kp_path):
    kp = pd.read_csv(kp_path)
    EXC = {"PO line": ("Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance", "Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows"),
           "invoice line": ("Invoices dated after cut-off do not exist", "Each invoice line maps to exactly one GRN line; partial payments live in allocations"),
           "allocation": ("Unpaid invoices appear in open/overdue, not here", "One payment can cover several lines and vice versa; count allocations, not payments"),
           "NCR / GRN line": ("—", "Max one NCR per GRN line"), "NCR": ("NCRs with blank dates excluded from that duration", "—"), "CAPA": ("Open CAPAs excluded", "—"),
           "RFQ event": ("MRO spot buys have no RFQ", "One award per RFQ"), "bid evaluation": ("Unqualified bids (technical < 60) still ranked but flagged", "Join on bid_id only"),
           "3-way exception": ("—", "One exception row per exception invoice line"), "note": ("—", "Notes link to one invoice line"), "supplier": ("—", "Aggregate fact by supplier first"),
           "PR line": ("—", "PR line : PO line = 1:1")}
    with open(os.path.join(O, "kpi_catalogue.md"), "w") as h:
        h.write("# KPI catalogue – Chili Mili S2P (BOM v1.0)\nComputed by `analytics_s2p.py`; 19 headline KPIs re-computed with Excel formulas in `excel/…xlsx` sheet KPI_Check (all match).\n"
                "Default filters (all KPIs): PO issue date in horizon, all demand sources, all origins; dashboards add slicers for date, demand source, origin, material type and supplier category.\n\n"
                "| Step | KPI | Baseline | Unit | Grain | Formula | Exclusions | Double-counting risk & control |\n|---|---|---|---|---|---|---|---|\n")
        for x in kp.itertuples():
            e, dc = EXC.get(x.grain, ("—", "—"))
            h.write(f"| {x.step} | {x.kpi.strip()} | {x.value:,.2f} | {x.unit} | {x.grain} | `{x.formula}` | {e} | {dc} |\n")
        h.write("\n## Composite indices (ASSUMED weights)\n- Supplier score = 0.35·OTIF + 0.30·quality acceptance + 0.15·invoice accuracy + 0.20·price score (PPV % −10..+20 mapped to 100..0). Grades A ≥85, B 75–85, C 60–75, D <60.\n"
                "- Supply risk = 35·top-supplier share + 20·import + 20·criticality (A 1, B 0.5, C 0.1) + 15·lead time/60 + 10·(1−OTD). Kraljic: high spend = top 30% of spend share; high risk ≥ 55.\n"
                "- Bid evaluation = 0.4·technical + 0.6·commercial (commercial = 100 × lowest bid / bid).\n")
    print("kpi catalogue rows", len(kp))
