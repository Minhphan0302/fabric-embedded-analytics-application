import json
import random
from pathlib import Path
from datetime import date, datetime, timedelta
from collections import defaultdict

SEED = 43
random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"

START_DATE = date(2025, 1, 1)
END_DATE = date(2026, 12, 31)


def load(name):
    return json.loads(
        (DATA / name).read_text(encoding="utf-8")
    )


def save(name, records):
    (DATA / name).write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )
    print(f"{name:<32} {len(records):>8,} records")


properties = load("dim_property.json")
assets = load("dim_asset.json")
dates = load("dim_date.json")
orders = load("fact_work_order.json")


# ==================================================
# FACT: PREVENTIVE MAINTENANCE
# ==================================================

maintenance = []

for asset in assets:

    for period in range(8):

        year = 2025 + period // 4
        month = (period % 4) * 3 + 1

        scheduled = date(
            year, month, random.randint(1, 28)
        )

        status = random.choices(
            ["Completed", "Overdue", "Cancelled"],
            weights=[88, 9, 3]
        )[0]

        completed = None
        actual_cost = 0
        on_time = None

        estimated_cost = round(
            random.uniform(80, 800), 2
        )

        if status == "Completed":

            completed = scheduled + timedelta(
                days=random.randint(-3, 12)
            )

            completed = max(completed, START_DATE)

            on_time = completed <= scheduled

            actual_cost = round(
                estimated_cost *
                random.uniform(0.85, 1.2), 2
            )

        maintenance.append({
            "maintenance_id":
                f"PM{len(maintenance)+1:06d}",

            "asset_id": asset["asset_id"],
            "property_id": asset["property_id"],

            "date_key":
                int(scheduled.strftime("%Y%m%d")),

            "scheduled_date": scheduled.isoformat(),

            "completed_date":
                completed.isoformat()
                if completed else None,

            "maintenance_type": "Preventive",
            "status": status,
            "on_time": on_time,
            "estimated_cost": estimated_cost,
            "actual_cost": actual_cost
        })


# ==================================================
# FACT: FINANCIAL PERFORMANCE
# ==================================================

work_order_costs = defaultdict(float)
maintenance_costs = defaultdict(float)

for row in orders:

    if row["status"] == "Completed":

        month = row["completed_at"][:7]

        key = (row["property_id"], month)

        work_order_costs[key] += row["actual_cost"]


for row in maintenance:

    if row["status"] == "Completed":

        month = row["completed_date"][:7]

        key = (row["property_id"], month)

        maintenance_costs[key] += row["actual_cost"]


finance = []

for prop in properties:

    area = prop["floor_area_sqm"]

    for year in [2025, 2026]:

        for month in range(1, 13):

            year_month = f"{year}-{month:02d}"

            key = (
                prop["property_id"],
                year_month
            )

            budget = round(
                area * random.uniform(1.5, 2.5), 2
            )

            work_order_cost = round(
                work_order_costs[key], 2
            )

            preventive_cost = round(
                maintenance_costs[key], 2
            )

            utilities_cost = round(
                area * random.uniform(0.3, 0.6), 2
            )

            staffing_cost = round(
                area * random.uniform(0.4, 0.7), 2
            )

            other_cost = round(
                area * random.uniform(0.1, 0.3), 2
            )

            actual = round(
                work_order_cost +
                preventive_cost +
                utilities_cost +
                staffing_cost +
                other_cost,
                2
            )

            finance.append({
                "finance_id":
                    f"FIN{len(finance)+1:06d}",

                "property_id": prop["property_id"],
                "date_key": year * 10000 + month * 100 + 1,
                "year_month": year_month,

                "budget": budget,
                "actual_cost": actual,

                "work_order_cost": work_order_cost,
                "maintenance_cost": preventive_cost,
                "utilities_cost": utilities_cost,
                "staffing_cost": staffing_cost,
                "other_cost": other_cost,

                "budget_variance":
                    round(budget - actual, 2),

                "currency": "USD"
            })


# ==================================================
# FACT: ENERGY AND SUSTAINABILITY
# ==================================================

energy = []

for prop in properties:

    area = prop["floor_area_sqm"]

    base_intensity = random.uniform(0.12, 0.25)

    for day in dates:

        month = day["month"]

        seasonal_factor = (
            1.25 if month in [6, 7, 8] else
            1.10 if month in [5, 9] else
            1.0
        )

        weekend_factor = (
            0.75 if day["is_weekend"] else 1.0
        )

        electricity = round(
            area *
            base_intensity *
            seasonal_factor *
            weekend_factor *
            random.uniform(0.9, 1.1),
            2
        )

        water = round(
            area *
            random.uniform(0.0015, 0.004) *
            weekend_factor,
            2
        )

        emission_factor = 0.45

        energy.append({
            "energy_id":
                f"ENG{len(energy)+1:07d}",

            "property_id": prop["property_id"],
            "date_key": day["date_key"],

            "electricity_kwh": electricity,
            "water_m3": water,

            "electricity_cost":
                round(electricity * 0.15, 2),

            "water_cost":
                round(water * 1.2, 2),

            "emission_factor_kg_per_kwh":
                emission_factor,

            "carbon_emissions_kg":
                round(
                    electricity * emission_factor, 2
                ),

            "energy_intensity_kwh_sqm":
                round(electricity / area, 4)
        })


# ==================================================
# FACT: SERVICE QUALITY
# ==================================================

service_quality = []

for order in orders:

    if order["status"] != "Completed":
        continue

    if random.random() > 0.72:
        continue

    if order["within_sla"]:

        rating = random.choices(
            [1, 2, 3, 4, 5],
            weights=[1, 3, 11, 35, 50]
        )[0]

    else:

        rating = random.choices(
            [1, 2, 3, 4, 5],
            weights=[12, 23, 35, 20, 10]
        )[0]

    completed = datetime.fromisoformat(
        order["completed_at"]
    ).date()

    feedback_date = min(
        completed + timedelta(
            days=random.randint(0, 7)
        ),
        END_DATE
    )

    service_quality.append({
        "feedback_id":
            f"FB{len(service_quality)+1:06d}",

        "work_order_id": order["work_order_id"],
        "property_id": order["property_id"],
        "vendor_id": order["vendor_id"],

        "date_key":
            int(feedback_date.strftime("%Y%m%d")),

        "rating": rating,
        "satisfied": rating >= 4,
        "complaint": rating <= 2,

        "feedback_category":
            "Positive" if rating >= 4 else
            "Neutral" if rating == 3 else
            "Negative"
    })


# ==================================================
# EXPORT
# ==================================================

print("\nBUSINESS FACT GENERATION")
print("=" * 55)

save("fact_maintenance.json", maintenance)
save("fact_finance.json", finance)
save("fact_energy.json", energy)
save("fact_service_quality.json", service_quality)

print("=" * 55)
print(f"Random seed: {SEED}")
print("Business fact generation completed.")
