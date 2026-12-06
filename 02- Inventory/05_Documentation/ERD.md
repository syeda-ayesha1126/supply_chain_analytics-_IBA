# Relational model
```mermaid
erDiagram
 PRODUCT ||--o{ BOM_HEADER : parent
 BOM_HEADER ||--o{ BOM_LINE : contains
 MATERIAL ||--o{ BOM_LINE : component_when_material
 EQUIPMENT ||--o{ EQUIPMENT_MATERIAL_LINK : uses
 MATERIAL ||--o{ EQUIPMENT_MATERIAL_LINK : linked
 SITE ||--o{ POLICY : holds
 POLICY ||--o{ DEMAND_DAILY : governs
 POLICY ||--o{ INVENTORY_DAILY : governs
 POLICY ||--o{ REPLENISHMENT_ORDER : governs
 DEMAND_DAILY ||--|| INVENTORY_DAILY : daily_key
 POLICY ||--o{ EXCEPTION : flags
 SITE ||--o{ PRODUCTION_DAILY : produces
```
Conceptual ERD: product and material IDs form a shared item domain; BOM components may also be subassemblies. Policy key is SKU + location. Daily key adds date. Orders use order_id. Supplier category joins use supplier + material for external purchases only. Aggregate orders before joining daily facts.
