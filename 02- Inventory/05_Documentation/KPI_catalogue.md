# KPI catalogue

| KPI | Formula | Grain / filter | Exclusion or risk |
|---|---|---|---|
| Mean demand | mean(gross demand) | SKU-location, calendar days | Include zero days |
| Demand SD | sample SD(gross demand) | SKU-location | Do not pool units |
| Lead time | mean(actual receipt minus order date) | completed orders, SKU-location | Exclude open orders |
| Lead SD | sample SD(actual lead days) | completed orders | Sparse history provisional |
| Safety stock | Z sqrt(L SDd² + mean_d² SDL²) | SKU-location | Independence assumption |
| ROP | mean_d × L + SS | SKU-location | Not on-hand trigger |
| EOQ | sqrt(2 × annual demand × order cost / annual holding cost) | SKU-location | MOQ, lot and capacity screening |
| Fill rate | sum fulfilled / sum gross | regional finished goods for consumer KPI | Exclude plant transfers and components |
| Stockout days | sum stockout flag | SKU-location | Not unique network days |
| Turns | annualized issues / average closing stock | SKU-location | Network value-based turns require transfer elimination |
| Days supply | last stock / mean demand | SKU-location | Zero demand undefined |
| Inventory value | closing stock × unit value | snapshot, sum PKR | Do not sum daily snapshots as capital |
| ABC | annual gross demand × unit value, cumulative share | separate FG and material scopes | Avoid double counting across stages |
| XYZ | SD / mean | SKU-location | zero mean undefined |
| Relevant cost | ordering + holding + shortage | scenario test period | excludes purchase and overhead |
| Slow mover | positive closing stock and no issues in last 90 days | SKU-location | not lot age or expiry |
| On-time receipt | completed receipts on/before expected date / completed receipts | supplier or region | open orders excluded; report separately |
| Production shortfall | planned minus completed packs | plant-day | not automatically material-specific root cause |

Service target is cycle service, not realized fill rate. Never average percentages without denominators.
