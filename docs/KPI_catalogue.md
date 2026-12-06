# KPI catalogue

| KPI | Formula | Grain | Filters / exclusions | Double-counting risk |
|---|---|---|---|---|
| Freight cost per pouch | sum(freight_pkr) / sum(shipped_qty) | lane, zone, month | exclude zero-quantity lines | primary + secondary are separate legs: add, do not average |
| Cost per tonne-km | sum(freight_pkr) / sum(tonnes x road_km) | lane | shipped > 0 | tonnes from pouches x 6 kg/288 |
| On-time % | count(delivered <= promised) / count(delivered) | shipment | open (undelivered) lines excluded | none |
| OTIF % | count(on time AND shipped = ordered) / count(delivered) | shipment | open lines excluded | none |
| Damage rate | sum(damaged) / sum(shipped) | shipment | - | - |
| Fill rate (capacity) | served / unconstrained demand | model x horizon | capacity-only; differs from M2 inventory fill 82.9% | do not mix with OTIF |
| Plant / DC utilisation | throughput / capacity | node x month | - | DC throughput counted once at outbound |
| Total landed cost | production + primary + handling + secondary + DC fixed + co-pack retainer + holding | model | excludes lost-sales penalty | holding re-computed once (pooled) |
| Total cost incl. penalty | landed cost + unmet x penalty | model | penalty is a proxy | - |
| Cost-to-serve | total landed cost / units served | model | - | - |
| Annualised saving | (baseline - plan total incl. penalty) / 2 | model | 24-month horizon | - |
| Safety stock (pooled) | z x sqrt(L x sum_r(share x sigma_r)^2 + sigmaL^2 x mu^2) | DC | from M2 parameters | regions treated as independent |
