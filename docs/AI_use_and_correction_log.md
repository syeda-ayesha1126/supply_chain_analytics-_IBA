# AI-use and correction log

START PROMPT
Use the approved product/BOM v1.0 and unit conversions from Assignment 1 as upstream inputs. Never invent
a conflicting product definition or shipment UOM.
Act as a distribution network optimisation consultant, operations researcher and Python engineer. Company
Ismail Industries Limited (PSX: ISIL), product CandyLand Chili Mili 18 g pouch (SKU FG-CM-018, BOM v1.0),
UOM pouch; 24 pouches = 1 display box; 12 boxes = 1 carton (288 pouches per carton), plant/import nodes
Ismail Industries plant, Hub (Balochistan); candidate contract packer, Lahore region (speculative),
customer level distributor within demand zone, regions Karachi, Lahore, Islamabad/Rawalpindi, Faisalabad,
Multan, Peshawar (the six Milestone 2 regional locations, used as candidate DCs), planning horizon
24 months (July 2024 to June 2026), transaction count about 18,700 shipment lines. First prepare a public
evidence pack and propose 3–6 candidate DCs, 8–15 demand zones and feasible road/rail lanes. Generate linked
synthetic CSVs for nodes, demand, supply, distances, freight, DC costs, shipments, service, inventory
parameters, contracts and scenarios. Demand must reconcile to a transparent estimated product volume, and
seasonal indices must average 1.0 annually. Distances should be mapped or explicitly estimated using a
circuity factor. Include lane-specific freight and lead time, truck constraints, fixed and handling costs,
plant/DC capacities, minimum commitments, OTIF and service windows. Carry forward inventory safety stock and
holding cost assumptions from Assignment 1. Create as-is baseline, allocation LP, location-allocation MILP,
five scenarios and sensitivity analysis. Return mathematical formulation, runnable PuLP or OR-Tools code,
Excel Solver guidance, feasibility checks and role-specific Distribution Manager, COO and CEO dashboards.
DATA PROVENANCE: Tag every important input REAL (verified public fact with document/page/URL), DERIVED
(formula), ASSUMED (rationale and low/base/high range), or SYNTHETIC (generation method and seed). Never
claim access to confidential company records. Do not invent citations. Use PKR, explicit units and one
selected product or tightly defined product family. Build reproducible Python code (seed 42), export
normalized CSVs and a dashboard-ready fact table at a clearly documented grain. Validate foreign keys, date
order, quantities, costs, units, missingness and totals; preserve deliberately open cases. Do not duplicate
totals when joining one-to-many tables. Supply a README, data dictionary, evidence pack, assumptions
register, validation report and limitations. If file creation is unavailable, provide runnable Google Colab
code, not fictitious download links. Work in phases: ask up to eight clarifying questions, propose schema
and assumptions, wait for student approval, generate, validate, analyse and then design dashboards. After
each phase state what to verify.
OUTPUT: A public-evidence table; linked CSVs; fixed-seed Python/Colab generator; data dictionary; ERD; KPI
formulas and definitions; Excel Power Query import and relationship steps; validation test results;
baseline and scenario outputs; three dashboard wireframes; an AI error/correction log; and a ZIP packaging
script. For each KPI show formula, grain, filters, exclusions and double-counting risks. Do not assert that
generated files or tests exist unless executed.
END PROMPT