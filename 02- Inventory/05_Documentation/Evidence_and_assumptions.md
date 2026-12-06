# Evidence and assumptions register

Public source leads recorded in the prior BOM README (not independently re-opened in this stage; verify before marking REAL):

| Claim | Source | Status |
|---|---|---|
| CandyLand brand | https://ismailindustries.com.pk/companies/candyland | Prior evidence, recheck |
| Pouch and case configuration | https://ismailindustries.com.pk/wp-content/themes/IIL/assets/pdf/catalogue_export.pdf p.29 | Prior evidence, recheck |
| 18 g variant | https://exhibitor-manual-004.s3.ap-south-1.amazonaws.com/Production/exb_doc/2005/1089/ODT_Product_Catalogue_2023-24.pdf p.12 | Prior evidence, recheck |
| Ingredient clues from another variant | https://zakiasianfoods.de/product/jelly-chillimilli-18-bag/ | Not proof of selected recipe |

| Input | Tag | Base / sensitivity | Rationale |
|---|---|---|---|
| M1 unit to pouch | ASSUMED | 1 unit = 18 g pouch; alternative requires regeneration | Consistency with M1 |
| Ingredient quantities and yields | ASSUMED | See BOM Requirements_1000 low/base/high | No proprietary recipe |
| Sites and suppliers | ASSUMED | Hub plus six regional locations; categories only | Network teaching model |
| Lead times | SYNTHETIC | See policy lead_low/high; stress +30% | Supplier uncertainty |
| Demand | SYNTHETIC | Seed 42; volatility +25% | Preserve M1 reference |
| Service | ASSUMED | 90/95/98% | Cycle-service sensitivity |
| Holding cost | ASSUMED | Base policy rates; +20% stress | No internal costs |
| Shortage and order costs | ASSUMED | See costs_and_policy; sensitivity still needed | Relevant cost proxy |
| Disruption | ASSUMED | +10 days on 15% of potential order days | Stress test |
| ROP, EOQ, fill and costs | DERIVED | Formula and scenario outputs | Reproducible calculations |

All transactions synthetic; no actual supplier or facility assignment verified. See 00_BOM/README.md for ten verification items and original source leads.
