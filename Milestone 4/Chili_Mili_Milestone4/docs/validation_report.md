# Validation report - Chili Mili S2P (BOM v1.0)

Executed by `validate_s2p.py` on the generated data. Result: **111 PASS / 0 FAIL** of 111 checks.

## Foreign keys
| Check | Result | Detail |
|---|---|---|
| pr_lines.pr_id -> pr_header | PASS | 0 orphans of 10000 |
| pr_approvals.pr_id -> pr_header | PASS | 0 orphans of 321 |
| pr_lines.material_id -> dim_material | PASS | 0 orphans of 10000 |
| rfq_header.material_id -> dim_material | PASS | 0 orphans of 92 |
| rfq_bids.rfq_id -> rfq_header | PASS | 0 orphans of 262 |
| rfq_bids.supplier_id -> dim_supplier | PASS | 0 orphans of 262 |
| rfq_awards.bid_id -> rfq_bids | PASS | 0 orphans of 92 |
| contracts.award_id -> rfq_awards | PASS | 0 orphans of 92 |
| contracts.supplier_id -> dim_supplier | PASS | 0 orphans of 92 |
| po_header.supplier_id -> dim_supplier | PASS | 0 orphans of 6920 |
| po_header.plant_id -> dim_plant | PASS | 0 orphans of 6920 |
| po_lines.po_id -> po_header | PASS | 0 orphans of 10000 |
| po_lines.pr_line_id -> pr_lines | PASS | 0 orphans of 10000 |
| po_lines.contract_id -> contracts | PASS | 0 orphans of 8937 |
| po_lines.material_id -> dim_material | PASS | 0 orphans of 10000 |
| po_lines.equipment_id -> dim_equipment | PASS | 0 orphans of 834 |
| po_approvals.po_id -> po_header | PASS | 0 orphans of 6920 |
| shipments.po_id -> po_header | PASS | 0 orphans of 9640 |
| grn_lines.po_line_id -> po_lines | PASS | 0 orphans of 10442 |
| grn_lines.shipment_id -> shipments | PASS | 0 orphans of 10442 |
| quality_inspections.grn_line_id -> grn_lines | PASS | 0 orphans of 10442 |
| ncr.inspection_id -> quality_inspections | PASS | 0 orphans of 244 |
| capa.ncr_id -> ncr | PASS | 0 orphans of 215 |
| invoice_lines.invoice_id -> invoice_header | PASS | 0 orphans of 10399 |
| invoice_lines.po_line_id -> po_lines | PASS | 0 orphans of 10399 |
| invoice_lines.grn_line_id -> grn_lines | PASS | 0 orphans of 10399 |
| credit_debit_notes.invoice_line_id -> invoice_lines | PASS | 0 orphans of 763 |
| payment_allocations.payment_id -> payments | PASS | 0 orphans of 10499 |
| payment_allocations.invoice_line_id -> invoice_lines | PASS | 0 orphans of 10499 |
| dim_bom_component.component_id -> dim_material | PASS | 0 orphans of 18 |
| bridge_equipment_material.material_id -> dim_material | PASS | 0 orphans of 18 |
| grn_lines.grn_header_id -> grn_headers | PASS | 0 orphans of 10442 |
| grn_headers.shipment_id -> shipments_asn | PASS | 0 orphans of 9640 |
| bid_evaluations.bid_id -> supplier_bids | PASS | 0 orphans of 262 |
| supplier_communications.ncr_id -> ncr_cases | PASS | 0 orphans of 1126 |
| three_way_match_exceptions.invoice_line_id -> invoice_lines | PASS | 0 orphans of 782 |
| pr_headers.plant_id -> dim_plant | PASS | 0 orphans of 217 |

## Duplicates
| Check | Result | Detail |
|---|---|---|
| pr_lines.pr_line_id unique | PASS | 10000 rows |
| po_lines.po_line_id unique | PASS | 10000 rows |
| grn_lines.grn_line_id unique | PASS | 10442 rows |
| invoice_lines.invoice_line_id unique | PASS | 10399 rows |
| payments.payment_id unique | PASS | 10499 rows |
| payment_allocations.allocation_id unique | PASS | 10499 rows |
| dim_supplier.supplier_id unique | PASS | 51 rows |
| dim_material.material_id unique | PASS | 35 rows |
| fact_po_line.po_line_id unique | PASS | 10000 rows |
| Each GRN line invoiced at most once | PASS |  |

## Dates
| Check | Result | Detail |
|---|---|---|
| PR line date <= PR approval <= PO approved <= PO issue | PASS |  |
| PO created <= approved | PASS |  |
| PO issue <= dispatch <= GRN | PASS | 0 dispatch-before-PO |
| Imports: dispatch <= customs clearance <= GRN | PASS | 709 import receipts |
| Invoice date >= PO issue date | PASS |  |
| Payment date >= invoice date | PASS |  |
| NCR notified <= supplier response | PASS |  |
| No transaction after cut-off 2026-06-28 (PR, PO, GRN, invoice, payment, NCR) | PASS |  |
| NCR notified <= acknowledged <= response | PASS |  |
| Supplier communications on/after NCR notification and <= cut-off | PASS |  |

## Quantities
| Check | Result | Detail |
|---|---|---|
| received = accepted + rejected (each GRN line) | PASS |  |
| No negative quantities | PASS |  |
| Sum GRN received <= ordered | PASS |  |
| pending = ordered - received >= 0 | PASS |  |
| pcs-UOM quantities are whole numbers | PASS |  |
| Billed qty = received qty of the GRN invoiced | PASS |  |

## Costs & FX
| Check | Result | Detail |
|---|---|---|
| USD lines: unit_price_PKR = doc x fx | PASS |  |
| PKR lines: fx = 1 and PKR = doc | PASS |  |
| line_value = qty x unit price PKR | PASS |  |
| PPV = (price - std) x qty | PASS |  |
| FX within assumed band 276-290 PKR/USD | PASS | min 276.00 max 279.36 |
| Invoice gross = net x (1+tax) | PASS |  |
| Payments PKR = doc x fx | PASS |  |
| Volume-discount lines: PO price = list x (1 - discount) | PASS | 2969 lines |

## Units
| Check | Result | Detail |
|---|---|---|
| PO line UOM = material base UOM | PASS |  |
| GRN UOM = PO line UOM | PASS |  |

## Missing values
| Check | Result | Detail |
|---|---|---|
| po_lines mandatory fields | PASS | 0 nulls |
| po_header mandatory fields | PASS | 0 nulls |
| pr_lines mandatory fields | PASS | 0 nulls |
| pr_header mandatory fields | PASS | 0 nulls |
| grn_lines mandatory fields | PASS | 0 nulls |
| invoice_lines mandatory fields | PASS | 0 nulls |
| invoice_header mandatory fields | PASS | 0 nulls |
| payments mandatory fields | PASS | 0 nulls |

## BOM
| Check | Result | Detail |
|---|---|---|
| Chili Mili BOM lines carry bom_component_id in dim_bom_component | PASS | 1768 lines |
| All Chili Mili lines tagged bom_version 1.0 | PASS |  |
| Non-Chili Mili lines carry no BOM reference | PASS |  |
| bom_component_id matches material_id | PASS |  |
| Chili Mili ordered qty = production x BOM v1.0 gross factor (per material; pcs round-up <=1/line; kg/m 3-dp rounding <=0.0005/line) | PASS | 3,325,248 pouches; mismatches [] |

## Mapping
| Check | Result | Detail |
|---|---|---|
| Contract supplier = PO supplier and contract material = PO material | PASS |  |
| PO issue date inside contract window (+/- 60 d lead buffer) | PASS |  |
| MRO spares only on Maintenance-department PRs | PASS |  |
| Spares never carry a BOM component | PASS |  |
| GRN line date and PO = GRN header | PASS |  |

## 3-way match
| Check | Result | Detail |
|---|---|---|
| MATCHED lines: billed qty = accepted qty, price = PO price (0.5%), tax 18% | PASS |  |
| Every EXCEPTION line has an actual qty/price/tax variance | PASS | 782 exceptions = 7.5% |
| Blocked invoices have no payment | PASS |  |
| Exception table rows = invoice lines flagged EXCEPTION | PASS |  |

## Totals
| Check | Result | Detail |
|---|---|---|
| PO header value = sum of its lines | PASS |  |
| Fact spend = po_lines spend (no join duplication) | PASS | PKR 185,148,133 |
| Fact invoiced = invoice_lines total | PASS |  |
| Fact paid = allocation total = payments total | PASS |  |
| Fact accepted qty = GRN accepted total | PASS |  |
| Allocations per invoice line <= payable | PASS |  |
| Committed >= invoiced net >= 0 at PO-line level (excl. price/tax overbilling) | PASS |  |

## Volume
| Check | Result | Detail |
|---|---|---|
| At least 130 fields across normalized schema | PASS | 366 |
| Exactly 10,000 PO-line records | PASS | 10000 |
| All 28 brief tables present | PASS |  |

## Open cases
| Check | Result | Detail |
|---|---|---|
| Open PO lines exist | PASS | 296 (3.0%) |
| Unresolved NCRs exist | PASS | 52 of 244 |
| Unpaid / overdue invoices exist | PASS | 2041 PO lines with open payable |

## Sourcing
| Check | Result | Detail |
|---|---|---|
| Weighted score = 0.4 x technical + 0.6 x commercial | PASS |  |
| Every award = rank-1 evaluated bid | PASS |  |
| Off-contract lines have no contract_id and a reference contract | PASS | 385 off-contract lines (3.9%) |

