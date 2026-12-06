"""Central assumptions for MGT-353 Milestone 3 (distribution network optimisation).

Illustrative model built from public information and synthetic data. Not company internal data.
Every parameter carries a provenance tag: REAL, DERIVED, ASSUMED or SYNTHETIC.
Change values here only; all scripts read from this file.
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parents[1]
M2 = ROOT / "inputs_from_M2"          # copies of the Milestone 2 files used as upstream inputs
DATA = ROOT / "data"
OUT = ROOT / "outputs"
SEED = 42

DISCLAIMER = "Illustrative model built from public information and synthetic data. Not company internal data."

COMPANY = "Ismail Industries Limited (PSX: ISIL)"
PRODUCT = "CandyLand Chili Mili 18 g pouch (FG-CM-018), BOM v1.0"
SKU = "FG-CM-018"

# ---- Unit conversions carried from BOM v1.0 (Assignment 1 / Milestone 2) ----
POUCHES_PER_BOX = 24          # REAL (catalogue p.29, per M2 BOM README)
BOXES_PER_CARTON = 12         # REAL (catalogue p.29, per M2 BOM README)
POUCHES_PER_CARTON = POUCHES_PER_BOX * BOXES_PER_CARTON  # DERIVED = 288
NET_KG_PER_POUCH = 0.018      # REAL pack size (18 g variant)
FILM_KG_PER_POUCH = 0.0008    # ASSUMED in BOM v1.0
CARTON_GROSS_KG = 6.0         # ASSUMED: 288 x 18.8 g = 5.41 kg + boxes/carton board (range 5.7-6.5)
TONNES_PER_POUCH = CARTON_GROSS_KG / POUCHES_PER_CARTON / 1000  # DERIVED shipped gross tonnes per pouch

# ---- Horizon ----
HORIZON_START = "2024-07-01"  # last 24 months of the M2 synthetic history
HORIZON_END = "2026-06-30"

# ---- Nodes. Coordinates are approximate public city-centre coordinates (decimal degrees). ----
# Plants
PLANTS = {
    # id: (name, lat, lon, status, provenance, note)
    "HUB": ("Ismail Industries plant, Hub (Balochistan)", 25.05, 66.90, "existing",
            "INFERRED", "Hub location from M2 evidence lead (retailer address); product-to-plant assignment not verified"),
    "CPL": ("Candidate contract packer, Lahore region", 31.40, 74.20, "candidate",
            "ASSUMED", "SPECULATIVE option: no actual co-packer identified; tests a second finished-goods source in the north"),
}
# Candidate DCs = the six regional locations already used in M2 (as-is network has all six open)
DCS = {
    "KHI": ("Karachi regional DC", 24.86, 67.01),
    "LHR": ("Lahore regional DC", 31.52, 74.36),
    "ISB": ("Islamabad/Rawalpindi regional DC", 33.65, 73.05),
    "FSD": ("Faisalabad regional DC", 31.42, 73.08),
    "MUX": ("Multan regional DC", 30.20, 71.47),
    "PEW": ("Peshawar regional DC", 34.01, 71.58),
}
# Demand zones: (name, lat, lon, M2 region, share of M2 region demand, max service days)
# Shares are ASSUMED (no public split available); they sum to 1.0 within each M2 region.
ZONES = {
    "Z01": ("Karachi", 24.86, 67.01, "KHI", 0.60, 2),
    "Z02": ("Hyderabad", 25.40, 68.37, "KHI", 0.20, 2),
    "Z03": ("Sukkur", 27.70, 68.86, "KHI", 0.12, 2),
    "Z04": ("Quetta", 30.18, 66.99, "KHI", 0.08, 3),
    "Z05": ("Lahore", 31.52, 74.36, "LHR", 0.70, 2),
    "Z06": ("Gujranwala-Sialkot", 32.16, 74.19, "LHR", 0.30, 2),
    "Z07": ("Islamabad-Rawalpindi", 33.65, 73.05, "ISB", 1.00, 2),
    "Z08": ("Faisalabad", 31.42, 73.08, "FSD", 0.75, 2),
    "Z09": ("Sargodha", 32.08, 72.67, "FSD", 0.25, 2),
    "Z10": ("Multan", 30.20, 71.47, "MUX", 0.65, 2),
    "Z11": ("Bahawalpur", 29.40, 71.68, "MUX", 0.35, 2),
    "Z12": ("Peshawar", 34.01, 71.58, "PEW", 1.00, 2),
}
DISTRIBUTORS_PER_ZONE = {"Z01": 10, "Z02": 4, "Z03": 3, "Z04": 2, "Z05": 8, "Z06": 4,
                         "Z07": 6, "Z08": 4, "Z09": 2, "Z10": 4, "Z11": 2, "Z12": 4}  # ASSUMED

# ---- Distance ----
CIRCUITY = 1.25            # ASSUMED road/straight-line factor (range 1.15-1.40)
KM_PER_DAY_SECONDARY = 350 # ASSUMED secondary truck progress incl. drops
KM_PER_DAY_PRIMARY = 550   # ASSUMED FTL progress per day

def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dphi = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))

def road_km(lat1, lon1, lat2, lon2, circuity=CIRCUITY):
    return max(8.0, haversine_km(lat1, lon1, lat2, lon2) * circuity)  # 8 km floor for intra-city

# ---- Production / supply ----
BOM_POUCH_MATERIAL_COST = 6.01869718  # DERIVED: M2 product_and_bom.csv, FG-CM-018 direct materials (PKR/pouch)
SUPPLY = {
    # plant: monthly dispatch capacity (pouches), variable cost PKR/pouch, min commitment/month, fixed contract fee PKR/month
    "HUB": dict(capacity=140_000, var_cost=BOM_POUCH_MATERIAL_COST, min_commit=0, contract_fee=0,
                cap_prov="DERIVED/ASSUMED: M2 production_daily max month 137,376 packs, rounded to 140,000 line allocation",
                cost_prov="DERIVED: BOM v1.0 direct material cost; conversion cost excluded (same for both options except co-pack fee)"),
    "CPL": dict(capacity=35_000, var_cost=BOM_POUCH_MATERIAL_COST + 0.80, min_commit=10_000, contract_fee=60_000,
                cap_prov="ASSUMED: speculative co-packer slot (range 20k-50k/month)",
                cost_prov="ASSUMED: BOM materials + PKR 0.80/pouch co-pack fee (range 0.50-1.20); PKR 60,000/month retainer"),
}

# ---- Freight (ASSUMED; no public lane tariff used) ----
FREIGHT = {
    # primary = plant->DC FTL; secondary = DC->zone distributor delivery (multi-SKU truck, cost allocated per carton)
    "primary": dict(truck_rate_pkr_km=230.0, truck_cap_cartons=1000, fixed_pkr_per_unit=0.02, min_charge_pkr=0.0),
    "secondary": dict(truck_rate_pkr_km=110.0, truck_cap_cartons=250, fixed_pkr_per_unit=0.03, min_charge_pkr=25.0),
}
FUEL_SHARE_OF_FREIGHT = 0.45   # ASSUMED (range 0.35-0.55)
VOLUME_DISCOUNT = dict(rate=0.08, threshold_pouches_year=1_200_000)  # ASSUMED primary-lane discount scenario

def per_pouch_km(kind):
    f = FREIGHT[kind]
    return f["truck_rate_pkr_km"] / f["truck_cap_cartons"] / POUCHES_PER_CARTON

# ---- DC costs: allocated, avoidable 3PL space for this SKU (ASSUMED) ----
DC_COSTS = {
    # fixed monthly PKR (avoidable if closed), handling PKR/pouch, monthly throughput capacity (pouches)
    "KHI": dict(fixed=25_000, handling=0.12),
    "LHR": dict(fixed=22_000, handling=0.12),
    "ISB": dict(fixed=18_000, handling=0.13),
    "FSD": dict(fixed=18_000, handling=0.12),
    "MUX": dict(fixed=18_000, handling=0.12),
    "PEW": dict(fixed=18_000, handling=0.13),
}
DC_THROUGHPUT_TURNS = 4.0   # ASSUMED: monthly throughput capacity = M2 storage capacity x 4

# ---- Inventory (linked to M2) ----
HOLDING_RATE = 0.22                       # DERIVED from M2 costs_and_policy.csv
UNIT_VALUE = 7.06069718                   # DERIVED from M2 costs_and_policy.csv (PKR/pouch)
HOLDING_PKR_PER_UNIT_YEAR = HOLDING_RATE * UNIT_VALUE   # = 1.5534 (matches M2)
ORDER_COST = 600.0                        # DERIVED from M2 (FG replenishment order cost)
Z_SERVICE = 1.64485362695147              # DERIVED from M2 (95% cycle service)
M2_SHORTAGE_COST = 2.11820915             # DERIVED from M2
LOST_SALE_PENALTY = UNIT_VALUE + M2_SHORTAGE_COST  # ASSUMED proxy = 9.18 PKR/pouch (range 8-12)

# ---- Shipment simulation ----
TARGET_SECONDARY_LINES = 16_500
DAMAGE_RATE = 0.002            # ASSUMED
LATE_PROB_BASE = 0.08          # ASSUMED, rises with lane length
