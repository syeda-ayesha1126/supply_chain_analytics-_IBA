# Evidence pack, assumptions register, limitations and AI-use log
Illustrative model built from public information and synthetic data. Not company internal data.

## 1. Public evidence (REAL – sources actually checked)
| # | Fact | Used for | Source |
|---|---|---|---|
| E1 | Candyland (IIL subsidiary, 1990) introduced soft jellies such as Chilli Milli | Product scope | Wikipedia, "Ismail Industries" – https://www.Wikipedia.org/wiki/Ismail_Industries |
| E2 | IIL export literature lists Units 1–4 at H.I.T.E., Hub, Balochistan | Site PLT-HUB (Chili Mili unit INFERRED) | IIL export catalogue copy – https://www.scribd.com/doc/299834050/Export |
| E3 | Manufacturing units in Balochistan, Port Qasim and Lahore | Import receiving node WH-KHI (ILLUSTRATIVE) | EMIS company profile – https://emis.cn/php/company-profile/PK/Ismail_Industries_Limited_en_2614398.html |
| E4 | Astro Films, IIL's flexible-packaging division, operates in Hub and Karachi | Related-party film supplier option (use ASSUMED) | IIL corporate briefing (PSX) – https://dps.psx.com.pk/download/document/242244.pdf |
| E5 | Standard sales tax 18% on goods | Invoice tax | PwC Tax Summaries – https://taxsummaries.pwc.com/Pakistan/Corporate/Other-taxes |
| E6 | SBP USD/PKR 279.6231 (13 Feb 2026); 277.6723 (7 Aug 2026) | FX anchor | ARY News citing SBP M2M; SBP – https://www.sbp.org.pk/assets/document/conversion-rates-07-august-2026.pdf |
| E7 | 18 g pouch, 24 per box, 12 boxes per carton, 12-month shelf life | BOM v1.0 pack structure | IIL export catalogue p.29 (checked in Milestone 2) – https://ismailindustries.com.pk/wp-content/themes/IIL/assets/pdf/catalogue_export.pdf |
Not found / not used: actual IIL suppliers, prices, contracts, terms, lead times, defect rates, recipe. 2024–25 FX not verified (path ASSUMED). Ticker shown by PSX/Wikipedia as ISIL; course brief uses IIL.

## 2. Assumptions register (ASSUMED unless stated; low / base / high)
| ID | Assumption | Low | Base | High | Rationale |
|---|---|---|---|---|---|
| A1 | Chili Mili share of shared-material volume | 10% | 15% | 25% | Chili Mili is one of several Candyland jelly/candy lines |
| A2 | Price escalation | 3%/yr | 6%/yr | 10%/yr | Pakistan input inflation; drives PPV vs v1.0 standard |
| A3 | USD/PKR path | 276 | 278–281 | 290 | Anchored to E6, random walk |
| A4 | Imported materials | – | gelatin, tamarind flavour, colour blend, ascorbic acid, SP-001/007/008/010 | – | Typical import dependence |
| A5 | Bid price spread vs escalated standard | 0.93 | 1.00 | 1.10 | INT +3% landed premium |
| A6 | Bid evaluation weights | – | 40% technical / 60% commercial | – | Qualification threshold 60 |
| A7 | Savings baseline | std × esc × 1.00 | × 1.04 | × 1.08 | Budget / last-paid proxy |
| A8 | Off-contract (maverick) buying | 2% | 4% | 8% | Spot premium 3–10% over contract |
| A9 | Agreed volume discount | 0% | 0–3% by contract | 3% | Tier = 60th percentile line qty |
| A10 | Volume discount not applied on invoice | 4% | 8% of eligible lines | 18% | Discount leakage |
| A11 | Supplier on-time probability | 0.88 | – | 0.985 | |
| A12 | Partial delivery | 3% | – | 12% | |
| A13 | Defect probability per receipt | 0.5% | – | 3.5% (×1.5 packaging) | |
| A14 | Invoice error | 1% | – | 5% | Plus all lines with rejected qty billed in full |
| A15 | Payment terms | – | DOM Net 30/45/60, 2/10 Net 30; INT LC at sight, 30% adv | – | |
| A16 | Late payment / early-pay discount taken | – | 7.5% / 55% | – | |
| A17 | Approval matrix | – | PM all; Head SC > PKR 2 m; CFO > PKR 10 m | – | |
| A18 | Scenario model: outage length | 4 wk | 8 wk | 12 wk | Supplier failure scenario |
| A19 | Current safety stock | 1 wk | 2 wk | 4 wk | Milestone 2 policy level |
| A20 | Lost contribution per pouch-equivalent | PKR 2 | PKR 4 | PKR 6 | Drives failure cost |
| A21 | Emergency premium / holding rate / defect cost / late cost | – | 25% / 22% / 1.5 / 3% | – | Cost model for LP |
| A22 | Dual-source cap / surge capacity | – | 70% / 30% | – | Improved policy constraints |
| A23 | Cost of capital | 10% | 12% | 15% | SBP policy rate 11.5% + spread (rate not verified at SBP) |

## 3. Limitations
- Synthetic suppliers, prices and events; results show the method, not IIL performance.
- OTHER_CANDYLAND volumes are scaled from Chili Mili demand, not real portfolio data.
- The v1.0 inventory simulation was not re-run on the new GRNs; Chili Mili receipts reconcile to BOM requirements in total only.
- Each GRN line is invoiced once (no consolidated invoices). No customs duty, LC charges or hedging.
- Scenario OTIF effects use simple pass-through factors (ASSUMED); the LP covers non-MRO materials with ≥ 2 qualified bids.
- Some deliberately open PO lines are very old (up to ~700 days) – realistic as an ageing/governance finding, but a real ERP would close or cancel them.
- Excel tables are static copies; Power Query refresh steps are documented rather than embedded. Excel slicers must be added in Excel (openpyxl cannot create them); the Streamlit app has working slicers.

## 4. AI-use log (prompts, code changes, errors corrected)
Prompts used: BOM validation prompt (00_BOM/BOM_Prompt.md), course S2P master prompt (Phase 1–7), Milestone 4 guideline review. AI = Claude; all code executed and checked in this workspace.
| # | Issue | Detected by | Correction |
|---|---|---|---|
| C1 | FX lookup failed for PRs before horizon | runtime error | FX table ±120 days |
| C2 | First build 8,526 PO lines (< required) | run summary | Twice-weekly A-class call-offs |
| C3 | Weekly PO headers contained PRs approved after issue date | date check | PO header = supplier × issue day |
| C4 | Dispatch / invoice / payment dates before predecessors | date checks | Clamped to predecessor |
| C5 | Rounding gaps in price, PPV, payment FX | cost/FX checks | Derive PKR from rounded doc values |
| C6 | "MISSING_GRN" exceptions had no variance | 3-way recheck | Code removed |
| C7 | Event rates above agreed defaults | KPI review | Supplier parameters re-tuned |
| C8 | BOM tolerance must allow pcs round-up / 3-dp rounding | BOM check | Explicit tolerance |
| C9 | Brand spelling | student decision | "Chili Mili" |
| C10 | On-time % counted unreceived lines as late (CM MRO reported 77%, true 91.7%) | Streamlit vs analytics reconciliation | Filter to Y/N flags |
| C11 | Power BI suggested though brief requires Excel | student query | Excel + Power Query + Streamlit |
| C12 | Guideline requires exactly 10,000 PO lines (had 10,848) and 28 named tables | guideline review | Merge selected call-off pairs (qty preserved); rename/add tables |
| C13 | Missing bid evaluations, GRN headers, supplier communications, 3-way exception table, sites/departments, volume discounts, off-contract buys | guideline review | Added to generator + 15 new validation checks |
| C14 | PuLP 4 API change and no CBC solver available | runtime error | Switched LP to scipy.optimize.linprog (HiGHS) |
| C15 | Supplier-failure scenario chose a different "largest" supplier per material and ignored lost production | result review | Single largest supplier by spend fails; lost contribution added; buffer policy added |
| C16 | 3 PO lines and 1 NCR dated after cut-off | Streamlit total mismatch, then new validator check | Clamped to cut-off; check extended to PR/PO/NCR |
| C17 | Dashboard KPI cards truncated PKR values | screenshot review | Shorter number format |
