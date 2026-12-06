# Inventory policy recommendation — Chili Mili
MGT-353 | Ismail Industries Limited | Portfolio Milestone 2

Illustrative model built from public information and synthetic data. Not company internal data.

## Decision
Pilot a continuous-review (ROP, Q) policy for critical ingredients and regional finished goods, subject to working capital and capacity approval. Do not deploy the model as an actual company policy without operational validation.

## Evidence and results
The model preserves 156 weeks of Milestone 1 reference demand and uses an assumed 18 g pouch conversion. The historical synthetic regional fill rate is 82.91%; the separate 364-day policy replay starts from different conditions and has a baseline of 95.52%. The improved 95% cycle-service policy reaches 98.83% regional fill rate and reduces relevant modelled cost from PKR 4,988,893 to 981,705 (80.3%). Average inventory investment rises by PKR 980,517. These are screening estimates, not realized savings.

Glucose syrup illustrates the decision: calculated safety stock 255.24 kg, ROP 649.01 kg and unconstrained EOQ 1257.01 kg versus current assumed ROP 257.81 kg. The candidate order multiple is 1500 kg; verify capacity and supplier terms. Prioritize AX ingredients and packaging; low-value critical materials also need availability controls.

## Risk and implementation
The 98% target gives 98.91% fill and PKR 913,807 relevant cost, but needs PKR 1,423,570 average stock. Treat it as a candidate for critical items, not a universal target. Disruption reduces fill to 88.12%; qualify alternative suppliers and monitor lead-time reliability. Lower shortage penalties, tighter cash limits, expiry and correlated lead times could reverse the recommendation. At the 95% policy, ordering plus holding costs alone are lower than baseline in this replay, but omitted capital, expiry and network constraints could change the ranking.

Inventory manager: review reorder alerts daily and investigate high-cover items. COO: monitor material availability, late receipts and production shortfalls weekly. CEO: approve a capped pilot and track service, inventory investment and relevant cost monthly. Obtain actual SKU pack conversions, lot receipts and expiry, demand/lost-sales records, production yields, supplier lead times, capacity and cost data before implementation.

## Limitations
Independent SKU-location replay does not enforce linked production/transfers; normal-demand and independent lead-time assumptions may fail during promotions or disruptions. EOQ assumes stable demand and costs, and ignores perishability. The 90-day slow-mover screen is not physical lot aging. Native Power Query and slicers still require desktop Excel work.

GitHub URL: [insert actual repository URL before submission].
