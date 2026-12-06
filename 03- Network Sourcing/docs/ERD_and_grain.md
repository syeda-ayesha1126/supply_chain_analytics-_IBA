# ERD and table grain

```
nodes (node_id PK) 1---* lanes_and_distances (lane_id PK; origin FK, destination FK) 1---1 freight_rates (lane_id PK/FK)
nodes[zone] 1---* demand_monthly (month, zone_id)            lanes 1---* shipments (shipment_id PK; lane_id FK)
nodes[plant] 1---1 supply (plant_id)   nodes[dc] 1---1 dc_costs (dc_id)   nodes[dc] 1---1 inventory_params (dc_id, sku)
constraints, scenarios: parameter tables (no FK)      outputs/network_flows_fact: model x month x lane flow
```
| Table | Grain | UOM |
|---|---|---|
| nodes | one plant/DC/zone | capacity pouches/month |
| demand_monthly | month x zone | pouches |
| supply | plant | pouches/month, PKR/pouch |
| lanes_and_distances | origin-destination lane | km, days |
| freight_rates | lane | PKR/pouch, PKR/pouch-km |
| dc_costs | DC | PKR/month, PKR/pouch |
| shipments | order line on a delivery | pouches, PKR |
| inventory_params | DC x SKU | pouches, days |
| network_flows_fact | model x month x lane | pouches, PKR |

Double-counting rule: never merge demand_monthly into shipments row-wise; aggregate shipments to month x zone first.
