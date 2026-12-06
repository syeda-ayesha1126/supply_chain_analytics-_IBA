# Validation report (executed)

Illustrative model built from public information and synthetic data. Not company internal data.

28 of 28 checks passed.

| Check | Result | Detail |
|---|---|---|
| Primary keys unique | PASS | node_id, shipment_id, lane_id unique |
| FK lanes -> nodes | PASS | all lane origins/destinations exist in nodes |
| FK freight -> lanes | PASS | one freight row per lane |
| FK shipments -> lanes | PASS | 18 lanes used |
| FK demand -> zones | PASS |  |
| FK dc_costs/inventory -> DCs | PASS |  |
| No shipment on service-infeasible lane | PASS | 0 rows |
| Date order order_date <= dispatch_date | PASS | 0 violations |
| Date order order_date <= promised_date | PASS | 0 violations |
| Date order dispatch <= delivered | PASS | 0 violations |
| Quantities non-negative | PASS |  |
| Shipped <= ordered | PASS |  |
| Damage <= shipped | PASS |  |
| Secondary quantities in whole display boxes (24) | PASS | UOM from BOM v1.0 |
| Freight non-negative, positive when shipped | PASS |  |
| Units: tonnes = pouches x carton kg / 288 / 1000 | PASS |  |
| Missingness only in deliberate open cases | PASS | 37 open shipments with blank delivered_date (kept deliberately) |
| Shipment volume >= 15,000 rows | PASS | 18,708 rows (16,460 secondary, 2,248 primary) |
| Demand >= 24 months x all zones | PASS | 24 months x 12 zones |
| Seasonal index averages 1.0 per planning year | PASS | max deviation 1.67e-07 |
| Zone shares sum to 1 per M2 region | PASS |  |
| Demand reconciles to M2 regional totals | PASS | gross 3,327,601 vs M2 3,327,601; fulfilled 2,617,068 vs M2 2,617,068 |
| Secondary shipments reconcile to fulfilled demand (zone-month, box rounding) | PASS | max abs gap 12.0 pouches; total gap -60 |
| Ordered quantity reconciles to unconstrained demand (box rounding) | PASS | max abs gap 22.8 |
| Join shipments x lanes x freight does not inflate rows/volume | PASS | 18,708 rows after join |
| Join demand x zones does not duplicate demand | PASS |  |
| Primary inflow vs secondary outflow (24 m) | PASS | primary 2,594,880 vs secondary 2,617,008 (difference = DC stock change + box rounding) |
| Inventory parameters identical to M2 | PASS | safety stock carried forward |
