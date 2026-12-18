# Risk and ESG – Chili Mili supply chain

Risk and sustainability indicators for the Candyland Chili Mili supply chain, built from the data of the earlier milestones. ESG was not a course milestone; it was added to the capstone with faculty approval because PSX-listed companies are covered by the SECP *ESG Disclosure Guidelines for Listed Companies* (voluntary guidelines issued June 2024, revised December 2025 and aligned with the Pakistan Green Taxonomy).

> All data SYNTHETIC (seed 42), calibrated to public information. Not Ismail Industries internal data.

## Files
| File | What it is |
|---|---|
| `01_Risk_ESG_Indicators.ipynb` | Calculates every indicator and the risk register (run top to bottom) |
| `esg_indicators.csv` | 12 indicators across E, S and G |
| `network_co2_by_design.csv` | Freight CO₂e for each network design from Milestone 3 |
| `risk_register.csv` | 8 consolidated risks with likelihood, impact, evidence, mitigation and owner |

## Key findings
| Pillar | Finding |
|---|---|
| E | The **cost-optimal MILP network saves PKR 564k/yr but adds 1.6% freight CO₂e** (3.28 → 3.33 t/yr), because pouches travel further from fewer DCs. The co-packer option cuts freight CO₂e by 32%. Cost and carbon point in different directions. |
| E | 0.82 g of multi-layer printed film per pouch, about **1.43 tonnes of plastic per year** (FY2026). Packaging matters far more than freight for a light 18 g product. |
| E | Transit damage is low: 0.147% of pouches shipped. |
| S | 76.8% of spend goes to domestic suppliers. All gelatin is halal (certificates assumed on file). |
| G | 89.4% of PO lines are on contract; PKR 7.38m off-contract spend; 7.5% 3-way-match exceptions; 209 stale open POs: procurement control is the weakest ESG area. |

## Method
- Freight CO₂e = tonne-km from `03- Network Sourcing/outputs/network_flows_fact.csv` × 0.10614 kg CO₂e per tonne-km (road freight, diesel HGV, average laden; UK DEFRA/BEIS conversion factors 2022), annualised over the 24-month model.
- Packaging from the Milestone 4 BOM (`product_bom.csv`) × FY2026 production.
- Social and governance indicators from the Milestone 4 procure-to-pay data and KPI catalogue.
- Risk likelihood and impact are team judgements (1–5), each backed by an evidence figure from an earlier milestone.

## Limitations and what is out of scope
- The emission factor is a UK average; Pakistani trucks differ. Compare network designs rather than relying on absolute tonnes.
- Freight is only part of Scope 3. Ingredient and packaging life-cycle emissions are likely larger but need data we do not have.
- No energy, water, workforce, health and safety or community data exist in this project, so those SECP disclosure areas are excluded rather than invented.
