import json
from pathlib import Path
from collections import defaultdict
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"


def load(name):
    return json.loads(
        (DATA / name).read_text(encoding="utf-8")
    )


properties = load("dim_property.json")
assets = load("dim_asset.json")
dates = load("dim_date.json")
orders = load("fact_work_order.json")

maintenance = load("fact_maintenance.json")
finance = load("fact_finance.json")
energy = load("fact_energy.json")
quality = load("fact_service_quality.json")

property_map = {
    r["property_id"]: r for r in properties
}

asset_map = {
    r["asset_id"]: r for r in assets
}

order_map = {
    r["work_order_id"]: r for r in orders
}

date_keys = {r["date_key"] for r in dates}

wo_cost = defaultdict(float)
pm_cost = defaultdict(float)

for r in orders:
    if r["status"] == "Completed":
        key = (
            r["property_id"],
            r["completed_at"][:7]
        )
        wo_cost[key] += r["actual_cost"]

for r in maintenance:
    if r["status"] == "Completed":
        key = (
            r["property_id"],
            r["completed_date"][:7]
        )
        pm_cost[key] += r["actual_cost"]


def unique(rows, key):
    return len({r[key] for r in rows}) == len(rows)


def close(a, b):
    return abs(a - b) < 0.011


checks = {

    "Maintenance unique IDs":
        unique(maintenance, "maintenance_id"),

    "Maintenance expected volume":
        len(maintenance) == 3840,

    "Maintenance asset relationship":
        all(
            r["asset_id"] in asset_map
            and asset_map[r["asset_id"]]["property_id"]
                == r["property_id"]
            for r in maintenance
        ),

    "Maintenance valid dates":
        all(r["date_key"] in date_keys for r in maintenance),

    "Maintenance completion rules":
        all(
            (
                r["completed_date"] is not None
                and r["on_time"] ==
                    (r["completed_date"] <= r["scheduled_date"])
                and r["actual_cost"] > 0
            )
            if r["status"] == "Completed"
            else (
                r["completed_date"] is None
                and r["on_time"] is None
                and r["actual_cost"] == 0
            )
            for r in maintenance
        ),

    "Finance unique IDs":
        unique(finance, "finance_id"),

    "Finance expected volume":
        len(finance) == 576,

    "Finance valid property and date":
        all(
            r["property_id"] in property_map
            and r["date_key"] in date_keys
            for r in finance
        ),

    "Finance unique monthly grain":
        len({
            (r["property_id"], r["year_month"])
            for r in finance
        }) == len(finance),

    "Finance cost reconciliation":
        all(
            close(
                r["actual_cost"],
                r["work_order_cost"] +
                r["maintenance_cost"] +
                r["utilities_cost"] +
                r["staffing_cost"] +
                r["other_cost"]
            )
            for r in finance
        ),

    "Finance work order reconciliation":
        all(
            close(
                r["work_order_cost"],
                wo_cost[(r["property_id"], r["year_month"])]
            )
            for r in finance
        ),

    "Finance maintenance reconciliation":
        all(
            close(
                r["maintenance_cost"],
                pm_cost[(r["property_id"], r["year_month"])]
            )
            for r in finance
        ),

    "Finance budget variance":
        all(
            close(
                r["budget_variance"],
                r["budget"] - r["actual_cost"]
            )
            for r in finance
        ),

    "Energy unique IDs":
        unique(energy, "energy_id"),

    "Energy expected volume":
        len(energy) == 17520,

    "Energy valid property and date":
        all(
            r["property_id"] in property_map
            and r["date_key"] in date_keys
            for r in energy
        ),

    "Energy unique daily grain":
        len({
            (r["property_id"], r["date_key"])
            for r in energy
        }) == len(energy),

    "Energy positive consumption":
        all(
            r["electricity_kwh"] > 0
            and r["water_m3"] > 0
            for r in energy
        ),

    "Carbon emission calculation":
        all(
            close(
                r["carbon_emissions_kg"],
                r["electricity_kwh"] *
                r["emission_factor_kg_per_kwh"]
            )
            for r in energy
        ),

    "Feedback unique IDs":
        unique(quality, "feedback_id"),

    "Feedback unique work orders":
        unique(quality, "work_order_id"),

    "Feedback completed work orders":
        all(
            r["work_order_id"] in order_map
            and order_map[r["work_order_id"]]["status"]
                == "Completed"
            for r in quality
        ),

    "Feedback property and vendor consistency":
        all(
            r["property_id"] ==
                order_map[r["work_order_id"]]["property_id"]
            and r["vendor_id"] ==
                order_map[r["work_order_id"]]["vendor_id"]
            for r in quality
        ),

    "Feedback valid ratings and dates":
        all(
            1 <= r["rating"] <= 5
            and r["date_key"] in date_keys
            for r in quality
        ),

    "Feedback satisfaction calculation":
        all(
            r["satisfied"] == (r["rating"] >= 4)
            and r["complaint"] == (r["rating"] <= 2)
            for r in quality
        )
}

print("\nBUSINESS FACT VALIDATION")
print("=" * 65)

for name, passed in checks.items():
    print(f"{name:<55} {'PASS' if passed else 'FAIL'}")

print("\nBUSINESS KPI SUMMARY")
print("=" * 65)

completed_pm = [
    r for r in maintenance
    if r["status"] == "Completed"
]

on_time_pm = [
    r for r in completed_pm
    if r["on_time"]
]

budget = sum(r["budget"] for r in finance)
actual = sum(r["actual_cost"] for r in finance)

print(f"Maintenance Tasks:        {len(maintenance):,}")
print(f"Maintenance Completion:   {len(completed_pm)/len(maintenance):.2%}")
print(f"On-time Maintenance:      {len(on_time_pm)/len(completed_pm):.2%}")

print(f"Total Budget:             ${budget:,.2f}")
print(f"Total Actual Cost:        ${actual:,.2f}")
print(f"Budget Variance:          ${budget-actual:,.2f}")

print(f"Electricity Consumption:  {sum(r['electricity_kwh'] for r in energy):,.2f} kWh")
print(f"Water Consumption:        {sum(r['water_m3'] for r in energy):,.2f} m3")
print(f"Carbon Emissions:         {sum(r['carbon_emissions_kg'] for r in energy)/1000:,.2f} tonnes")

print(f"Customer Feedback:        {len(quality):,}")
print(f"Average Rating:           {mean(r['rating'] for r in quality):.2f}/5")
print(f"Customer Satisfaction:    {mean(r['satisfied'] for r in quality):.2%}")
print(f"Complaint Rate:           {mean(r['complaint'] for r in quality):.2%}")

print("\nVALIDATION SUMMARY")
print("=" * 65)
print(f"Passed: {sum(checks.values())}/{len(checks)}")

if not all(checks.values()):
    raise SystemExit("Business fact validation failed.")

print("All business fact quality checks passed.")
