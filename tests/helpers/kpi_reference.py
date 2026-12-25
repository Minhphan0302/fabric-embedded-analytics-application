import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[2]

D = {
    p.stem: json.loads(p.read_text())
    for p in (ROOT / "data/synthetic").glob("*.json")
}

def total(rows, field):
    return sum(r[field] for r in rows)

def ratio(a, b):
    return 100 * a / b if b else None

def average(rows, field):
    return total(rows, field) / len(rows) if rows else None

def calculate(region="", property_id="", year=""):
    properties = [
        p for p in D["dim_property"]
        if (not region or p["region_id"] == region)
        and (not property_id or p["property_id"] == property_id)
    ]

    ids = {p["property_id"] for p in properties}

    def fact(name):
        return [
            r for r in D[name]
            if r["property_id"] in ids
            and (not year or str(r["date_key"]).startswith(year))
        ]

    w = fact("fact_work_order")
    m = fact("fact_maintenance")
    f = fact("fact_finance")
    e = fact("fact_energy")
    q = fact("fact_service_quality")

    a = [
        r for r in D["dim_asset"]
        if r["property_id"] in ids
    ]

    completed = [
        r for r in w if r["status"] == "Completed"
    ]

    backlog = [
        r for r in w
        if r["status"] in ("Open", "In Progress")
    ]

    lead = [
        r for r in completed
        if r["lead_time_hours"] is not None
    ]

    sla = sum(r["within_sla"] is True for r in completed)

    eligible = [
        r for r in completed
        if r["within_sla"] is not None
    ]

    healthy = sum(
        r["condition"].lower() == "good" for r in a
    )

    latest_year = max(
        int(str(r["date_key"])[:4])
        for name in ("fact_maintenance", "fact_work_order")
        for r in D[name]
    )

    mc = [r for r in m if r["completed_date"]]
    on_time = sum(r["on_time"] is True for r in mc)

    budget = total(f, "budget")
    actual = total(f, "actual_cost")
    estimated = total(m, "estimated_cost")
    maintenance_cost = total(m, "actual_cost")
    work_cost = total(w, "actual_cost")

    electricity = total(e, "electricity_kwh")
    water = total(e, "water_m3")
    carbon = total(e, "carbon_emissions_kg")
    ec = total(e, "electricity_cost")
    wc = total(e, "water_cost")

    vendors = {r["vendor_id"] for r in w}
    satisfied = sum(r["satisfied"] for r in q)
    complaints = sum(r["complaint"] for r in q)
    ratings = Counter(r["rating"] for r in q)

    completed_ids = {
        r["work_order_id"] for r in completed
    }

    covered = {
        r["work_order_id"] for r in q
        if r["work_order_id"] in completed_ids
    }

    return {
        "Portfolio Overview": {
            "Managed properties": len(properties),
            "Managed assets": len(a),
            "Good condition": ratio(healthy, len(a)),
            "Work orders": len(w),
            "SLA compliance": ratio(sla, len(completed)),
            "Maintenance on time": ratio(on_time, len(mc)),
            "Actual spending": actual,
            "Budget utilization": ratio(actual, budget),
            "Electricity (MWh)": electricity / 1000,
            "Carbon (tCO2e)": carbon / 1000,
            "Suppliers with work orders": len(vendors),
            "Average rating": average(q, "rating"),
            "Customer satisfaction": ratio(satisfied, len(q)),
        },

        "Work Order Intelligence": {
            "Total work orders": len(w),
            "Completed orders": len(completed),
            "Active backlog": len(backlog),
            "Completion rate": ratio(len(completed), len(w)),
            "SLA compliance": ratio(sla, len(completed)),
            "Average lead time": average(lead, "lead_time_hours"),
            "Total cost": work_cost,
            "Average cost per order": average(w, "actual_cost"),
        },

        "Asset Health & Reliability": {
            "Total assets": len(a),
            "Healthy assets": healthy,
            "Healthy asset rate": ratio(healthy, len(a)),
            "Assets requiring attention": len(a) - healthy,
            "Average asset age": (
                sum(max(0, latest_year - r["installation_year"])
                    for r in a) / len(a) if a else None
            ),
            "Asset-related work orders": len(w),
            "Maintenance cost": maintenance_cost,
            "Cost per asset": maintenance_cost / len(a) if a else None,
        },

        "Maintenance Planning": {
            "Scheduled maintenance": len(m),
            "Completed maintenance": len(mc),
            "Outstanding tasks": len(m) - len(mc),
            "Completion rate": ratio(len(mc), len(m)),
            "On-time compliance": ratio(on_time, len(mc)),
            "Estimated cost": estimated,
            "Actual cost": maintenance_cost,
            "Cost variance": maintenance_cost - estimated,
        },

        "Financial & Cost Control": {
            "Total budget": budget,
            "Actual spending": actual,
            "Budget variance": actual - budget,
            "Budget utilization": ratio(actual, budget),
            "Work orders cost": total(f, "work_order_cost"),
            "Maintenance cost": total(f, "maintenance_cost"),
            "Utilities cost": total(f, "utilities_cost"),
            "Staffing cost": total(f, "staffing_cost"),
        },

        "Energy & Carbon Insights": {
            "Electricity (MWh)": electricity / 1000,
            "Water (m3)": water,
            "Carbon (tCO2e)": carbon / 1000,
            "Daily energy intensity": average(
                e, "energy_intensity_kwh_sqm"
            ),
            "Electricity cost": ec,
            "Water cost": wc,
            "Utilities cost": ec + wc,
            "Electricity cost / kWh": (
                ec / electricity if electricity else None
            ),
        },

        "Supplier Performance": {
            "Active suppliers": len(vendors),
            "Assigned work orders": len(w),
            "Completion rate": ratio(len(completed), len(w)),
            "SLA compliance": ratio(
                sum(r["within_sla"] is True for r in eligible),
                len(eligible)
            ),
            "Total supplier cost": work_cost,
            "Cost per order": average(w, "actual_cost"),
            "Average rating": average(q, "rating"),
            "Customer satisfaction": ratio(satisfied, len(q)),
        },

        "Service Experience": {
            "Total feedback": len(q),
            "Average rating": average(q, "rating"),
            "Customer satisfaction": ratio(satisfied, len(q)),
            "Total complaints": complaints,
            "Complaint rate": ratio(complaints, len(q)),
            "Positive ratings": ratings[4] + ratings[5],
            "Negative ratings": ratings[1] + ratings[2],
            "Feedback coverage": ratio(len(covered), len(completed)),
        },
    }


if __name__ == "__main__":
    result = calculate()

    print("========== INDEPENDENT KPI BASELINE ==========")

    for report, metrics in result.items():
        print(f"\n========== {report.upper()} ==========")

        for name, value in metrics.items():
            display = (
                "N/A" if value is None
                else f"{value:,.6f}" if isinstance(value, float)
                else f"{value:,}"
            )
            print(f"{name:<34} {display:>20}")

    print("\n========== SUMMARY ==========")
    print(f"Dashboards: {len(result)}")
    print(f"KPI cards: {sum(map(len, result.values()))}")
    print("Source: Synthetic datasets")
    print("Method: Independent Python calculation")
