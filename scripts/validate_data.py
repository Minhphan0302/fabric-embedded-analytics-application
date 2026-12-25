import json
from pathlib import Path
from collections import Counter
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"


def load(name):
    return json.loads(
        (DATA / name).read_text(encoding="utf-8")
    )


regions = load("dim_region.json")
properties = load("dim_property.json")
assets = load("dim_asset.json")
vendors = load("dim_vendor.json")
categories = load("dim_category.json")
dates = load("dim_date.json")
orders = load("fact_work_order.json")

region_ids = {r["region_id"] for r in regions}
property_ids = {r["property_id"] for r in properties}
asset_ids = {r["asset_id"] for r in assets}
vendor_ids = {r["vendor_id"] for r in vendors}
category_ids = {r["category_id"] for r in categories}
date_keys = {r["date_key"] for r in dates}

asset_property = {
    r["asset_id"]: r["property_id"]
    for r in assets
}

checks = {
    "Unique region IDs":
        len(region_ids) == len(regions),

    "Unique property IDs":
        len(property_ids) == len(properties),

    "Unique asset IDs":
        len(asset_ids) == len(assets),

    "Unique vendor IDs":
        len(vendor_ids) == len(vendors),

    "Unique category IDs":
        len(category_ids) == len(categories),

    "Unique date keys":
        len(date_keys) == len(dates),

    "Unique work order IDs":
        len({r["work_order_id"] for r in orders}) == len(orders),

    "Valid property-region relationship":
        all(r["region_id"] in region_ids for r in properties),

    "Valid asset-property relationship":
        all(r["property_id"] in property_ids for r in assets),

    "Valid work order property":
        all(r["property_id"] in property_ids for r in orders),

    "Valid work order asset":
        all(r["asset_id"] in asset_ids for r in orders),

    "Asset belongs to selected property":
        all(
            asset_property.get(r["asset_id"]) == r["property_id"]
            for r in orders
        ),

    "Valid work order vendor":
        all(r["vendor_id"] in vendor_ids for r in orders),

    "Valid work order category":
        all(r["category_id"] in category_ids for r in orders),

    "Valid work order date":
        all(r["date_key"] in date_keys for r in orders),

    "Valid completed work orders":
        all(
            r["completed_at"] is not None
            and r["lead_time_hours"] is not None
            and datetime.fromisoformat(r["completed_at"])
                >= datetime.fromisoformat(r["created_at"])
            for r in orders
            if r["status"] == "Completed"
        ),

    "Valid incomplete work orders":
        all(
            r["completed_at"] is None
            and r["lead_time_hours"] is None
            and r["within_sla"] is None
            for r in orders
            if r["status"] != "Completed"
        ),

    "Valid SLA calculation":
        all(
            r["within_sla"] ==
            (r["lead_time_hours"] <= r["sla_target_hours"])
            for r in orders
            if r["status"] == "Completed"
        ),

    "Expected work order volume":
        len(orders) == 10000
}

print("\nDATA QUALITY VALIDATION")
print("=" * 60)

for name, passed in checks.items():
    print(f"{name:<50} {'PASS' if passed else 'FAIL'}")

completed = [
    r for r in orders
    if r["status"] == "Completed"
]

within_sla = [
    r for r in completed
    if r["within_sla"]
]

open_orders = [
    r for r in orders
    if r["status"] in ("Open", "In Progress")
]

print("\nBUSINESS KPI VALIDATION")
print("=" * 60)

print(f"Total Work Orders:       {len(orders):,}")
print(f"Completed:               {len(completed):,}")
print(f"Open / In Progress:      {len(open_orders):,}")
print(f"Completion Rate:         {len(completed)/len(orders):.2%}")
print(f"Within SLA:              {len(within_sla):,}")
print(f"SLA Compliance Rate:     {len(within_sla)/len(completed):.2%}")
print(f"Average Lead Time:       {sum(r['lead_time_hours'] for r in completed)/len(completed):.2f} hours")
print(f"Total Work Order Cost:   {sum(r['actual_cost'] for r in orders):,.2f}")

print("\nSTATUS DISTRIBUTION")

for status, count in Counter(
    r["status"] for r in orders
).items():
    print(f"{status:<20} {count:>8,}")

print("\nVALIDATION SUMMARY")
print("=" * 60)

passed = sum(checks.values())

print(f"Passed: {passed}/{len(checks)}")

if not all(checks.values()):
    raise SystemExit("Data validation failed.")

print("All data quality checks passed.")
