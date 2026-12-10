# Phase 7 – Dashboards: wireframes, Excel + Power Query build, Streamlit app
> Illustrative model built from public information and synthetic data. Not company internal data. A prebuilt workbook (`excel/Chili_Mili_S2P_Analysis.xlsx`) contains the data tables, auditable formula KPIs, dashboards and three independent checks; the steps below rebuild the same model with Power Query and the Data Model.
Chili Mili S2P · BOM v1.0 · SYNTHETIC data. Same KPI definitions as `kpi_catalogue.md`; same numbers in Excel and Streamlit (reconcile with `analytics/kpi_results.csv` and Excel sheet KPI_Check).

## 1. Wireframes

### 1.1 Procurement Manager – "run the week"
```
+---------------------------------------------------------------------------------+
| Filters: PO date | demand source | origin | material type | supplier category    |
+-----------+-----------+-----------+-------------+-------------+-----------------+
| Open PO   | On-time   | OTIF %    | 3-way exc.% | Open NCRs   | Discount leak   |
| lines     | delivery% |           |             |             | (PKR m)         |
+-----------+-----------+-----------+-------------+-------------+-----------------+
| Supplier scorecard table (spend, OTIF, reject%,    | Invoice exceptions by code  |
| invoice accuracy, PPV%, score, grade A-D)          | (bar)                       |
|                                                    +-----------------------------+
|                                                    | NCR status (bar)            |
+----------------------------------------------------+-----------------------------+
| Action list: open/overdue PO lines sorted by days past promise                   |
+---------------------------------------------------------------------------------+
| Cycle times: PR→PO, PO→GRN, GRN→invoice, GRN→payment (median days, bar)          |
+---------------------------------------------------------------------------------+
```
Grain: PO line (fact), invoice line, NCR. Decisions: chase late lines, release blocked invoices, escalate NCRs, renegotiate C-grade suppliers.

### 1.2 COO – "keep the line running"
```
+-----------+---------------+------------------+------------------+--------------+
| OTIF %    | Rejected      | Median PO→GRN    | Median PO→GRN    | MRO on-time %|
|           | value %       | imports (days)   | domestic (days)  |              |
+-----------+---------------+------------------+------------------+--------------+
| OTIF trend by origin (line, monthly)   | Critical material dependency index   |
|                                         | (bar, coloured Low/Medium/High)      |
+-----------------------------------------+--------------------------------------+
| Chili Mili BOM v1.0 coverage: ordered vs accepted vs pending, implied pouches  |
+---------------------------------------------------------------------------------+
| MRO by spare part: lines, spend, median lead, on-time %, open lines             |
+---------------------------------------------------------------------------------+
```
Decisions: dual-source high-dependency imports (tamarind flavour, colour blend, gelatin), raise safety stock on long-lead spares, check BOM coverage before production weeks.

### 1.3 CEO – "cost, cash and risk"
```
+-----------+-----------+-----------+-----------+-----------+-------------------+
| Total     | PPV vs    | Imported  | Open      | Overdue   | Top-5 supplier    |
| spend     | standard  | share %   | payables  | (PKR m)   | share %           |
+-----------+-----------+-----------+-----------+-----------+-------------------+
| Monthly spend by origin (stacked bar)   | Spend by supplier category (bar)     |
+-----------------------------------------+--------------------------------------+
| Scenario table: FX 300, escalation 3%/10%, lowest-bid re-sourcing,              |
| discount capture, +15-day terms, Chili Mili share 10%/25%                       |
+---------------------------------------------------------------------------------+
| Baseline KPI register                                                           |
+---------------------------------------------------------------------------------+
```
Decisions: FX/hedging stance on imports, payment-terms policy, supplier consolidation vs resilience.

## 2. Excel build (Power Query + Data Model + PivotTables)
Works in Excel 2016+ / Microsoft 365 for Windows (Power Pivot required for measures; Excel for Mac supports Power Query but not Power Pivot measures – use the calculated-column fallback in 2.5).

### 2.1 Import with Power Query
1. Data → Get Data → From File → **From Folder** → select `data/`. Click **Transform Data**.
2. Better practice: create one query per table. In the folder query, right-click each needed file's *Binary* → **Add as New Query**. Rename queries exactly as file names. Minimum set: `p2p_po_line_fact`, `supplier_master`, `materials`, `product_bom`, `invoice_lines`, `invoice_headers`, `payment_allocations`, `payment_headers`, `grn_lines`, `ncr_cases`.
3. In each query: Home → **Use First Row as Headers**; set types – all `*_date` → Date; `*_PKR`, `*_doc`, `*_qty`, `*_pct`, `fx_rate` → Decimal Number; IDs → Text. Check **View → Column quality** shows 0% errors.
4. Create a calendar: New Source → Blank Query →
   ```
   = let s=#date(2024,4,1), e=#date(2026,10,31),
         d=List.Dates(s, Duration.Days(e-s)+1, #duration(1,0,0,0)),
         t=Table.FromList(d, Splitter.SplitByNothing(), {"Date"}, null, ExtraValues.Error),
         t2=Table.TransformColumnTypes(t,{{"Date", type date}}),
         t3=Table.AddColumn(t2,"Month", each Date.StartOfMonth([Date]), type date)
     in t3
   ```
   Name it `Calendar`.
5. Home → **Close & Load To… → Only Create Connection** + tick **Add this data to the Data Model**.

### 2.2 Relationships (Data → Relationships, or Power Pivot → Diagram View)
| Many side (table[column]) | One side | Note |
|---|---|---|
| p2p_po_line_fact[supplier_id] | supplier_master[supplier_id] | |
| p2p_po_line_fact[material_id] | materials[material_id] | |
| p2p_po_line_fact[bom_component_id] | product_bom[bom_component_id] | blank for non-Chili Mili lines |
| p2p_po_line_fact[issue_date] | Calendar[Date] | active date |
| invoice_lines[po_line_id] | p2p_po_line_fact[po_line_id] | drill-through only |
| grn_lines[po_line_id] | p2p_po_line_fact[po_line_id] | drill-through only |
| invoice_lines[invoice_id] | invoice_headers[invoice_id] | |
| payment_allocations[invoice_line_id] | invoice_lines[invoice_line_id] | |
| payment_allocations[payment_id] | payment_headers[payment_id] | |
| ncr_cases[grn_line_id] | grn_lines[grn_line_id] | |
Keep all filters single-direction. Do **not** relate payments directly to p2p_po_line_fact (m:n via allocations).

### 2.3 Measures (Power Pivot → Measures → New Measure; DAX)
```
Spend PKR := SUM(p2p_po_line_fact[committed_spend_PKR])
PPV PKR := SUM(p2p_po_line_fact[ppv_PKR])
PPV % := DIVIDE([PPV PKR], [Spend PKR] - [PPV PKR])
Lines Received := CALCULATE(COUNTROWS(p2p_po_line_fact), p2p_po_line_fact[grn_count] > 0)
OTD % := DIVIDE(CALCULATE(COUNTROWS(p2p_po_line_fact), p2p_po_line_fact[on_time_flag] = "Y"), [Lines Received])
OTIF % := DIVIDE(CALCULATE(COUNTROWS(p2p_po_line_fact), p2p_po_line_fact[otif_flag] = "Y", p2p_po_line_fact[grn_count] > 0), [Lines Received])
Open PO Lines := CALCULATE(COUNTROWS(p2p_po_line_fact), p2p_po_line_fact[line_status] <> "closed")
Rejected Value % := DIVIDE(SUMX(p2p_po_line_fact, p2p_po_line_fact[rejected_qty] * p2p_po_line_fact[unit_price_PKR]),
                           SUMX(p2p_po_line_fact, (p2p_po_line_fact[accepted_qty] + p2p_po_line_fact[rejected_qty]) * p2p_po_line_fact[unit_price_PKR]))
3-way Exception % := DIVIDE(CALCULATE(COUNTROWS(invoice_lines), invoice_lines[three_way_match] = "EXCEPTION"), COUNTROWS(invoice_lines))
Median PR to PO := MEDIANX(p2p_po_line_fact, p2p_po_line_fact[pr_to_po_days])
Median PO to GRN := MEDIANX(FILTER(p2p_po_line_fact, NOT ISBLANK(p2p_po_line_fact[po_to_grn_days])), p2p_po_line_fact[po_to_grn_days])
Imported Share % := DIVIDE(CALCULATE([Spend PKR], p2p_po_line_fact[origin] = "INT"), [Spend PKR])
Open Payable PKR := SUM(p2p_po_line_fact[open_payable_PKR])
```
Check: with no filters, `Spend PKR` = 185.15 m, `OTIF %` = 84.8%, `3-way Exception %` = 7.5% (= `analytics/kpi_results.csv`).

### 2.4 Dashboard sheets
1. Insert → PivotTable → **From Data Model** (one per visual). Place on sheets `PM`, `COO`, `CEO` following the wireframes.
2. KPI cards: PivotTable with one measure, no rows; or `=CUBEVALUE("ThisWorkbookDataModel","[Measures].[OTIF %]", Slicer_origin)` in a formatted cell.
3. Charts: PivotChart → bar/line as in wireframe. OTIF trend: rows = Calendar[Month], legend = p2p_po_line_fact[origin], value = OTIF %.
4. Slicers: Insert Slicer on `Calendar[Month]`, `p2p_po_line_fact[demand_source]`, `p2p_po_line_fact[origin]`, `materials[type]`, `supplier_master[category]`. Right-click slicer → **Report Connections** → tick every pivot on all three sheets.
5. Static tables (scorecard, dependency, scenarios): load `analytics/*.csv` via Power Query as normal tables (Close & Load → Table).
6. Refresh: Data → **Refresh All** after re-running the generator.

### 2.5 Without Power Pivot (Mac / basic Excel)
Load `p2p_po_line_fact` to a sheet as a Table, add helper columns `received = IF([@grn_count]>0,1,0)`, `ontime = IF([@on_time_flag]="Y",1,0)`, `otif = IF([@otif_flag]="Y",1,0)`; build normal PivotTables and compute OTIF % = Sum of otif / Sum of received in a calculated field. Do not add invoice/GRN rows to this table.

## 3. Streamlit interactive dashboard
```
pip install streamlit pandas altair
streamlit run dashboard/app.py -- --data data --analytics analytics
```
Opens at http://localhost:8501 with three tabs (Procurement Manager, COO, CEO) and sidebar filters. Colab: `!pip install streamlit` then expose with a tunnel (e.g. `npx localtunnel --port 8501`), or deploy free on Streamlit Community Cloud from a GitHub repo containing `dashboard/`, `data/`, `analytics/` and a `requirements.txt` (`streamlit`, `pandas`, `altair`).
Filter logic: filters apply to `p2p_po_line_fact`; invoice, payment, GRN and NCR tables are restricted to the filtered PO lines, so no totals are duplicated. Scenario and baseline tables are full-dataset and labelled as such.
Tested headlessly with `streamlit.testing.AppTest`: 0 exceptions; unfiltered metrics equal the Phase 6 baseline.
