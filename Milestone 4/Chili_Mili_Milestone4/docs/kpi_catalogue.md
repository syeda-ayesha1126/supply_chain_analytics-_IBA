# KPI catalogue – Chili Mili S2P (BOM v1.0)
Computed by `analytics_s2p.py`; 19 headline KPIs re-computed with Excel formulas in `excel/…xlsx` sheet KPI_Check (all match).
Default filters (all KPIs): PO issue date in horizon, all demand sources, all origins; dashboards add slicers for date, demand source, origin, material type and supplier category.

| Step | KPI | Baseline | Unit | Grain | Formula | Exclusions | Double-counting risk & control |
|---|---|---|---|---|---|---|---|
| 3 | PR lines | 10,000.00 | count | PR line | `COUNT(pr_lines)` | — | PR line : PO line = 1:1 |
| 3 | Median PR line to approval | 1.00 | days | PO line | `MEDIAN(pr_line_approval_date - pr_line_date)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 3 | Required-by date met | 89.03 | % lines received | PO line | `lines with last GRN <= required_by / lines received` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 3 | Median RFQ cycle (issue to award) | 14.00 | days | RFQ event | `MEDIAN(award_date - rfq issue_date)` | MRO spot buys have no RFQ | One award per RFQ |
| 3 | Average bids per RFQ | 2.85 | bids | RFQ event | `AVG(bids_received)` | MRO spot buys have no RFQ | One award per RFQ |
| 3 | RFQs with >= 3 bids | 85.87 | % | RFQ event | `share of RFQs with 3+ bids` | MRO spot buys have no RFQ | One award per RFQ |
| 3 | Average technical score of awarded bids | 89.94 | 0-100 | bid evaluation | `AVG(technical_score | rank=1)` | Unqualified bids (technical < 60) still ranked but flagged | Join on bid_id only |
| 3 | Awards not at lowest price | 25.00 | % RFQs | bid evaluation | `rank-1 bid with commercial score < 100` | Unqualified bids (technical < 60) still ranked but flagged | Join on bid_id only |
| 3 | Contract compliance (spend) | 95.17 | % of non-MRO spend | PO line | `on-contract spend / non-MRO committed spend` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 3 | Off-contract (maverick) spend | 7.38 | PKR m | PO line | `SUM(committed | contract_compliance = N)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 3 | Off-contract price premium paid | 0.45 | PKR m | PO line | `SUM((price - contract price) x qty | off-contract)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | PO lines | 10,000.00 | count | PO line | `COUNT(po_lines)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Median PO approval to issue | 0.00 | days | PO line | `MEDIAN(issue - approved)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Median PR to PO issue | 3.00 | days | PO line | `MEDIAN(issue_date - pr_line_date)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Lines with partial receipts | 7.11 | % lines | PO line | `lines with grn_count > 1` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Open PO lines | 296.00 | count | PO line | `line_status <> closed` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Open order value (pending qty) | 6.52 | PKR m | PO line | `SUM(pending_qty x unit_price_PKR)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 4 | Accepted qty rate (value) | 99.28 | % received value | PO line | `accepted value / received value` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 5 | NCRs per 100 GRN lines | 2.34 | per 100 | NCR / GRN line | `COUNT(ncr) / COUNT(grn_lines) x 100` | — | Max one NCR per GRN line |
| 5 | Median NCR notify to acknowledgement | 2.00 | days | NCR | `MEDIAN(ack - notified)` | NCRs with blank dates excluded from that duration | — |
| 5 | Median NCR notify to response | 7.00 | days | NCR | `MEDIAN(response - notified)` | NCRs with blank dates excluded from that duration | — |
| 5 | Median NCR notify to resolution (CAPA closed) | 29.00 | days | CAPA | `MEDIAN(capa closed - notified)` | Open CAPAs excluded | — |
| 5 | NCRs unresolved at cut-off | 52.00 | count | NCR | `status <> closed` | NCRs with blank dates excluded from that duration | — |
| 5 | NCRs with no supplier response | 29.00 | count | NCR | `response date blank` | NCRs with blank dates excluded from that duration | — |
| 6 | Agreed volume discount value (PO) | 1.42 | PKR m | PO line | `SUM((list - net price) x qty x fx)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 6 | Volume discount not applied on invoice | 0.11 | PKR m | 3-way exception | `SUM(price variance | VOLUME_DISCOUNT_NOT_APPLIED)` | — | One exception row per exception invoice line |
| 6 | of which still unrecovered (open) | 0.01 | PKR m | 3-way exception | `same, status open` | — | One exception row per exception invoice line |
| 6 | Billed qty > accepted qty lines | 243.00 | count | invoice line | `billed_qty > accepted (agreed) qty` | Invoices dated after cut-off do not exist | Each invoice line maps to exactly one GRN line; partial payments live in allocations |
| 6 | 3-way match exception rate | 7.52 | % invoice lines | invoice line | `EXCEPTION lines / invoice lines` | Invoices dated after cut-off do not exist | Each invoice line maps to exactly one GRN line; partial payments live in allocations |
| 6 | exceptions: PRICE_MISMATCH | 1.87 | % invoice lines | 3-way exception | `count by code / invoice lines` | — | One exception row per exception invoice line |
| 6 | exceptions: QTY_BILLED_GT_ACCEPTED | 2.34 | % invoice lines | 3-way exception | `count by code / invoice lines` | — | One exception row per exception invoice line |
| 6 | exceptions: TAX_ERROR | 1.04 | % invoice lines | 3-way exception | `count by code / invoice lines` | — | One exception row per exception invoice line |
| 6 | exceptions: VOLUME_DISCOUNT_NOT_APPLIED | 2.28 | % invoice lines | 3-way exception | `count by code / invoice lines` | — | One exception row per exception invoice line |
| 6 | Credit notes | 1.64 | PKR m | note | `SUM(credit notes)` | — | Notes link to one invoice line |
| 6 | Debit notes | 0.02 | PKR m | note | `SUM(debit notes)` | — | Notes link to one invoice line |
| 6 | Partial-payment allocations | 12.74 | % allocations | allocation | `partial_flag = Y` | Unpaid invoices appear in open/overdue, not here | One payment can cover several lines and vice versa; count allocations, not payments |
| 6 | Payments after due date | 13.13 | % allocations | allocation | `days_after_due > 0` | Unpaid invoices appear in open/overdue, not here | One payment can cover several lines and vice versa; count allocations, not payments |
| 6 | Avg days late (late payments) | 20.58 | days | allocation | `AVG(days_after_due | > 0)` | Unpaid invoices appear in open/overdue, not here | One payment can cover several lines and vice versa; count allocations, not payments |
| 6 | Open payables at cut-off | 13.12 | PKR m | invoice line | `SUM(payable - allocations)` | Invoices dated after cut-off do not exist | Each invoice line maps to exactly one GRN line; partial payments live in allocations |
| 6 | Overdue balance at cut-off | 0.40 | PKR m | invoice line | `SUM(open | due_date < cut-off)` | Invoices dated after cut-off do not exist | Each invoice line maps to exactly one GRN line; partial payments live in allocations |
| 6 | Early-payment discount leakage | 0.07 | PKR m | invoice line | `available - taken (2/10 terms)` | Invoices dated after cut-off do not exist | Each invoice line maps to exactly one GRN line; partial payments live in allocations |
| 7 | OTIF | 84.77 | % lines received | PO line | `on time AND accepted >= ordered / lines received` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | On-time delivery | 87.15 | % lines received | PO line | `last GRN <= promised` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Lead-time variance mean (actual - promised) | -0.70 | days | PO line | `AVG(po_to_grn - promised_lead)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Lead-time variance std dev | 1.46 | days | PO line | `STDEV` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Quality acceptance (qty lines without rejection) | 97.50 | % lines received | PO line | `lines with rejected_qty = 0` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Top-5 supplier spend share | 58.92 | % | supplier | `top-5 committed / total` | — | Aggregate fact by supplier first |
| 7 | Supplier HHI | 1,068.12 | 0-10,000 | supplier | `SUM(share%^2)` | — | Aggregate fact by supplier first |
| 7 | Committed spend | 185.15 | PKR m (ex-tax) | PO line | `SUM(line_value_PKR)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Invoiced spend (net) | 177.99 | PKR m (ex-tax) | PO line | `SUM(invoice net PKR)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Invoiced spend (gross incl. 18% tax) | 210.00 | PKR m (incl. tax) | PO line | `SUM(invoice gross PKR)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Paid | 195.26 | PKR m (incl. tax, net of notes/discount) | PO line | `SUM(allocations)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | PPV vs BOM v1.0 standard | 6.58 | PKR m | PO line | `SUM((price - std) x qty)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | PPV % of standard | 3.69 | % | PO line | `PPV / standard value` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Negotiated savings | 10.40 | PKR m | PO line | `SUM((baseline - negotiated net price) x ordered)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Realised savings (as invoiced) | 9.50 | PKR m | PO line | `SUM((baseline - invoiced price) x invoiced qty)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |
| 7 | Savings leakage | 0.58 | PKR m | PO line | `SUM((invoiced - negotiated price) x invoiced qty)` | Lines not yet received excluded from delivery KPIs; MRO excluded from contract compliance | Use p2p_po_line_fact only; never sum after joining GRN/invoice/payment rows |

## Composite indices (ASSUMED weights)
- Supplier score = 0.35·OTIF + 0.30·quality acceptance + 0.15·invoice accuracy + 0.20·price score (PPV % −10..+20 mapped to 100..0). Grades A ≥85, B 75–85, C 60–75, D <60.
- Supply risk = 35·top-supplier share + 20·import + 20·criticality (A 1, B 0.5, C 0.1) + 15·lead time/60 + 10·(1−OTD). Kraljic: high spend = top 30% of spend share; high risk ≥ 55.
- Bid evaluation = 0.4·technical + 0.6·commercial (commercial = 100 × lowest bid / bid).
