# Step 8 - small instance validated by hand

Illustrative model built from public information and synthetic data. Not company internal data.
Picture Also given 

Instance: month 2025-08; one plant (HUB, capacity reduced to 20,000 pouches to make it bind); DCs KHI and MUX (both open, fixed cost ignored); zones Sukkur (Z03), Quetta (Z04), Multan (Z10). Demand = model demand for 2025-08, rounded. Lost-sale penalty 9.1789 PKR/pouch.

**Step 1 - unit cost of every feasible path** (PKR/pouch = production + primary + DC handling + secondary):

| Zone | DC | Production | Primary | Handling | Secondary | Path cost | Demand |
|---|---|---|---|---|---|---|---|
| Z03 | KHI | 6.0187 | 0.0438 | 0.12 | 0.7283 | 6.9108 | 6,479 |
| Z03 | MUX | 6.0187 | 0.7470 | 0.12 | 0.7490 | 7.6346 | 6,479 |
| Z04 | KHI | 6.0187 | 0.0438 | 0.12 | 1.1598 | 7.3423 | 4,319 |
| Z04 | MUX | 6.0187 | 0.7470 | 0.12 | 0.8522 | 7.7379 | 4,319 |
| Z10 | MUX | 6.0187 | 0.7470 | 0.12 | 0.0422 | 6.9279 | 12,127 |

**Step 2 - choose the cheapest path per zone.** **Step 3 - capacity** (20,000) < total demand (22,925); every path cost is below the penalty, so serve zones from cheapest to dearest path and leave the shortage on the dearest zone.

| Zone | DC | Path cost | Demand | Hand allocation | Unmet | PuLP allocation |
|---|---|---|---|---|---|---|
| Z03 | KHI | 6.9108 | 6,479 | 6,479 | 0 | 6,479 |
| Z10 | MUX | 6.9279 | 12,127 | 12,127 | 0 | 12,127 |
| Z04 | KHI | 7.3423 | 4,319 | 1,394 | 2,925 | 1,394 |

Hand objective = sum(allocation x path cost) + unmet x penalty = **PKR 165,873.38**; PuLP objective = **PKR 165,873.38**. Difference: 0.0000.

Flow balance: HUB dispatch = 20,000 = sum of zone allocations; each zone allocation + unmet = demand.
