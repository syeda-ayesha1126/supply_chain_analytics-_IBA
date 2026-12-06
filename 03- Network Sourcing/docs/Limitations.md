# Limitations

* All operational records are synthetic (seed 42); costs and capacities are assumptions; DC sites and the co-packer are speculative.
* Zone shares are assumed; regional demand comes from the M2 synthetic series (1 M1 unit = 1 pouch, an M2 assumption).
* Freight is linear per pouch-km in the optimiser; the per-line minimum charge is only in shipments.csv (secondary freight/pouch 0.22 in shipments vs 0.13 in the model; see outputs/freight_reconciliation_shipments_vs_model.csv). This understates secondary cost in both baseline and optimised plans, slightly favouring longer secondary hauls.
* DC fixed costs are treated as avoidable for this SKU. In a shared multi-SKU DC they are not, and the consolidation saving would disappear (reversal scan: below ~20% of assumed cost the MILP keeps 4-5 DCs).
* Monthly flow balance assumes no stock build at DCs; capacity fill rate (97%) is not comparable with the M2 inventory-policy fill rate (82.9%).
* Lost-sale penalty is a proxy (no net price data). Capex, closure/one-off costs and labour impacts are not modelled.
* Primary on-time of 50% is inherited from M2 synthetic replenishment orders (promised = order + 3 days); it reflects M2 assumptions, not real carriers.
* Single SKU: real DCs are justified by the whole portfolio; this model cannot decide a company-wide footprint.
