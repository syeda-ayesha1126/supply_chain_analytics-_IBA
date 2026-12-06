# Public evidence pack

Illustrative model built from public information and synthetic data. Not company internal data.

No confidential company records were used. Sources below were recorded in Milestone 2

| # | Claim used | Source | Tag | Use in model |
|---|---|---|---|---|
| 1 | Ismail Industries owns the CandyLand brand; PSX ticker ISIL | https://ismailindustries.com.pk/companies/candyland | REAL (recheck) | Company/product fit |
| 2 | Chili Mili 12-18 g pouch; 24 pouches/box; 12 boxes/carton; 12-month shelf life | https://ismailindustries.com.pk/wp-content/themes/IIL/assets/pdf/catalogue_export.pdf p.29 | REAL (recheck) | Shipment UOM: box = 24, carton = 288 |
| 3 | 18 g variant listed | https://exhibitor-manual-004.s3.ap-south-1.amazonaws.com/Production/exb_doc/2005/1089/ODT_Product_Catalogue_2023-24.pdf p.12 | REAL (recheck) | Pack size, tonnes conversion |
| 4 | Hub (Balochistan) address on a retailer page | https://zakiasianfoods.de/product/jelly-chillimilli-18-bag/ | INFERRED | HUB as the producing plant (not verified for this SKU) |
| 5 | City coordinates (Karachi, Lahore, ... Peshawar) | Approximate public city-centre coordinates | REAL (approx.) | Distances = haversine x circuity 1.25 |

**Speculative locations:** all six DC sites are M2 regional locations at city-centre coordinates (no actual warehouse verified); the Lahore-region co-packer (CPL) is a hypothetical option.

## What real company data would be needed to validate the decision
Actual plant-to-SKU assignment and line capacity; distributor list and order history; contracted primary and secondary freight tariffs by lane and fuel clause;
3PL/warehouse contracts showing which DC costs are avoidable if one SKU leaves; DC throughput limits; secondary delivery promises by channel;
actual stockouts vs capacity shortfalls; net selling price/contribution margin (to replace the lost-sale penalty proxy); co-packer quotes.
