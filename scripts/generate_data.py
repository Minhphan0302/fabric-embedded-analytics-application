import json
import random
from pathlib import Path
from datetime import date, datetime, timedelta

SEED = 42
random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "synthetic"
OUTPUT.mkdir(parents=True, exist_ok=True)

START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 31)
TOTAL_WORK_ORDERS = 10000


def save_json(filename, records):
    path = OUTPUT / filename
    path.write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )
    print(f"{filename:<30} {len(records):>8,} records")


# ==================================================
# DIMENSION: REGION
# ==================================================

regions = [
    {"region_id": "REG001", "region_name": "North"},
    {"region_id": "REG002", "region_name": "South"},
    {"region_id": "REG003", "region_name": "East"},
    {"region_id": "REG004", "region_name": "West"},
]


# ==================================================
# DIMENSION: PROPERTY
# ==================================================

property_types = [
    "Commercial Office",
    "Residential",
    "Retail",
    "Mixed Use"
]

properties = []

for i in range(1, 25):
    region = regions[(i - 1) % len(regions)]

    properties.append({
        "property_id": f"PROP{i:03d}",
        "property_name": f"Property {i:02d}",
        "region_id": region["region_id"],
        "property_type": random.choice(property_types),
        "floor_area_sqm": random.randint(5000, 50000)
    })


# ==================================================
# DIMENSION: CATEGORY
# ==================================================

category_names = [
    "Electrical",
    "Mechanical",
    "Plumbing",
    "HVAC",
    "Cleaning",
    "Security",
    "General Maintenance",
    "IT Infrastructure"
]

categories = [
    {
        "category_id": f"CAT{i:03d}",
        "category_name": name
    }
    for i, name in enumerate(category_names, 1)
]


# ==================================================
# DIMENSION: VENDOR
# ==================================================

vendors = []

for i in range(1, 21):
    vendors.append({
        "vendor_id": f"VEN{i:03d}",
        "vendor_name": f"Service Provider {i:02d}",
        "specialization": random.choice(category_names),
        "contract_status": "Active"
    })


# ==================================================
# DIMENSION: ASSET
# ==================================================

asset_types = [
    "Air Conditioning",
    "Elevator",
    "Water Pump",
    "Generator",
    "Lighting System",
    "Fire Protection",
    "Electrical Panel",
    "Security System"
]

assets = []

for prop in properties:
    for _ in range(20):
        i = len(assets) + 1

        assets.append({
            "asset_id": f"AST{i:04d}",
            "asset_name": f"Asset {i:04d}",
            "property_id": prop["property_id"],
            "asset_type": random.choice(asset_types),
            "installation_year": random.randint(2010, 2025),
            "condition": random.choices(
                ["Good", "Fair", "Poor"],
                weights=[70, 25, 5]
            )[0]
        })


# ==================================================
# DIMENSION: DATE
# ==================================================

dates = []
current = START_DATE

while current <= END_DATE:
    dates.append({
        "date_key": int(current.strftime("%Y%m%d")),
        "date": current.isoformat(),
        "year": current.year,
        "month": current.month,
        "month_name": current.strftime("%B"),
        "year_month": current.strftime("%Y-%m"),
        "quarter": (current.month - 1) // 3 + 1,
        "day_of_week": current.strftime("%A"),
        "is_weekend": current.weekday() >= 5
    })

    current += timedelta(days=1)


# ==================================================
# FACT: WORK ORDER
# ==================================================

sla_hours = {
    "Critical": 4,
    "High": 24,
    "Medium": 72,
    "Low": 168
}

assets_by_property = {}

for asset in assets:
    assets_by_property.setdefault(
        asset["property_id"], []
    ).append(asset)

work_orders = []

total_days = (END_DATE - START_DATE).days

as_of = datetime.combine(
    END_DATE + timedelta(days=1),
    datetime.min.time()
)

for i in range(1, TOTAL_WORK_ORDERS + 1):

    prop = random.choice(properties)

    asset = random.choice(
        assets_by_property[prop["property_id"]]
    )

    category = random.choice(categories)
    vendor = random.choice(vendors)

    priority = random.choices(
        ["Critical", "High", "Medium", "Low"],
        weights=[5, 20, 50, 25]
    )[0]

    status = random.choices(
        ["Completed", "In Progress", "Open", "Cancelled"],
        weights=[78, 10, 9, 3]
    )[0]

    created_date = START_DATE + timedelta(
        days=random.randint(0, total_days)
    )

    created_at = datetime.combine(
        created_date,
        datetime.min.time()
    ) + timedelta(hours=random.randint(0, 23))

    target = sla_hours[priority]

    completed_at = None
    lead_time_hours = None
    within_sla = None

    if status == "Completed":

        duration = round(
            target * random.uniform(0.1, 1.8),
            2
        )

        candidate = created_at + timedelta(hours=duration)

        if candidate < as_of:
            completed_at = candidate.isoformat()
            lead_time_hours = duration
            within_sla = duration <= target
        else:
            status = "In Progress"

    actual_cost = (
        round(random.uniform(25, 2500), 2)
        if status == "Completed"
        else 0
    )

    work_orders.append({
        "work_order_id": f"WO{i:06d}",
        "property_id": prop["property_id"],
        "asset_id": asset["asset_id"],
        "category_id": category["category_id"],
        "vendor_id": vendor["vendor_id"],
        "date_key": int(created_date.strftime("%Y%m%d")),
        "created_at": created_at.isoformat(),
        "completed_at": completed_at,
        "priority": priority,
        "status": status,
        "sla_target_hours": target,
        "lead_time_hours": lead_time_hours,
        "within_sla": within_sla,
        "actual_cost": actual_cost
    })


# ==================================================
# EXPORT
# ==================================================

print("\nSynthetic Data Generation")
print("=" * 48)

save_json("dim_region.json", regions)
save_json("dim_property.json", properties)
save_json("dim_category.json", categories)
save_json("dim_vendor.json", vendors)
save_json("dim_asset.json", assets)
save_json("dim_date.json", dates)
save_json("fact_work_order.json", work_orders)

print("=" * 48)
print(f"Random seed: {SEED}")
print(f"Output directory: {OUTPUT}")
print("Generation completed successfully.")
