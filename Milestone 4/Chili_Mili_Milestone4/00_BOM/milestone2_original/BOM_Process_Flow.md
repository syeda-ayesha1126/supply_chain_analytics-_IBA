# Illustrative process flow — Chili Mili v1.0
Not company internal data. Equipment and process are inferred, not verified installations.

```mermaid
flowchart TD
 A[Receiving and inspection] --> B[Weighing]
 B --> C[Cooking]
 C --> D[Flavour dosing]
 D --> E[Depositing]
 E --> F[Cooling and setting]
 F --> G[Demoulding]
 G --> H[Primary packing and inspection]
 H --> I[Display packing]
 I --> J[Carton packing]
```

```mermaid
flowchart TD
 CASE[Carton: 288 pouches] --> BOX[12 display boxes]
 CASE --> P[Carton, tape, label]
 BOX --> FG[24 retail pouches per box]
 BOX --> B[Display packaging]
 FG --> J[18 g bulk jelly]
 FG --> FILM[Printed film]
 J --> RM[13 assumed ingredient categories]
```
Maintenance and indirect consumables are separate from physical BOM; see Machine_MRO_Map.csv.
