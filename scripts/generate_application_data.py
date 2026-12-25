import json
import random
from pathlib import Path
from datetime import datetime, timedelta, timezone

SEED = 44
random.seed(SEED)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"
DATA.mkdir(parents=True, exist_ok=True)

ENVIRONMENTS = ["DEV", "UAT", "PROD"]

REFERENCE_TIME = datetime(
    2026, 12, 31, 23, 59, 59,
    tzinfo=timezone.utc
)


def save(name, records):
    (DATA / name).write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )
    print(f"{name:<32} {len(records):>8,} records")


# ==================================================
# AUTHORIZED USERS
# ==================================================

users = [
    {
        "user_id": "USR001",
        "display_name": "Demo Administrator",
        "email": "admin@example.com",
        "role": "System Administrator",
        "is_authorized": True,
        "is_active": True
    },
    {
        "user_id": "USR002",
        "display_name": "Demo Executive",
        "email": "executive@example.com",
        "role": "Executive",
        "is_authorized": True,
        "is_active": True
    },
    {
        "user_id": "USR003",
        "display_name": "Demo Operations Manager",
        "email": "operations@example.com",
        "role": "Operations Manager",
        "is_authorized": True,
        "is_active": True
    },
    {
        "user_id": "USR004",
        "display_name": "Demo Finance Analyst",
        "email": "finance@example.com",
        "role": "Finance Analyst",
        "is_authorized": True,
        "is_active": True
    },
    {
        "user_id": "USR005",
        "display_name": "Demo Guest",
        "email": "guest@example.com",
        "role": "Unauthorized User",
        "is_authorized": False,
        "is_active": True
    }
]


# ==================================================
# REPORT CATALOG
# ==================================================

report_definitions = [
    (
        "Executive Overview",
        "executive-overview",
        "Executive",
        "Portfolio-wide business performance."
    ),
    (
        "Work Order Analytics",
        "work-order-analytics",
        "Operations",
        "Work order performance and SLA monitoring."
    ),
    (
        "Asset Performance",
        "asset-performance",
        "Operations",
        "Asset condition and maintenance performance."
    ),
    (
        "Preventive Maintenance",
        "preventive-maintenance",
        "Operations",
        "Scheduled maintenance and compliance."
    ),
    (
        "Financial Performance",
        "financial-performance",
        "Finance",
        "Budget, expenditure and cost analysis."
    ),
    (
        "Energy & Sustainability",
        "energy-sustainability",
        "Operations",
        "Energy consumption and carbon emissions."
    ),
    (
        "Vendor Performance",
        "vendor-performance",
        "Vendor",
        "Vendor delivery and service performance."
    ),
    (
        "Service Quality",
        "service-quality",
        "Customer Experience",
        "Customer satisfaction and feedback."
    )
]

reports = []

for i, definition in enumerate(
    report_definitions, 1
):
    name, slug, category, description = definition

    reports.append({
        "report_id": f"RPT{i:03d}",
        "report_name": name,
        "slug": slug,
        "category": category,
        "description": description,
        "display_order": i,
        "is_active": True,
        "provider": "synthetic"
    })


# ==================================================
# REPORT ACCESS
# ==================================================

role_permissions = {
    "System Administrator": list(range(1, 9)),
    "Executive": list(range(1, 9)),
    "Operations Manager": [1, 2, 3, 4, 6],
    "Finance Analyst": [1, 5],
    "Unauthorized User": []
}

report_access = []

for environment in ENVIRONMENTS:

    for user in users:

        if not user["is_authorized"]:
            continue

        for report_number in role_permissions[
            user["role"]
        ]:

            report_access.append({
                "access_id":
                    f"ACC{len(report_access)+1:05d}",

                "user_id": user["user_id"],
                "report_id": f"RPT{report_number:03d}",
                "environment": environment,
                "permission": "View",
                "is_active": True
            })


# ==================================================
# SYNC ADMINISTRATORS
# ==================================================

sync_admins = [
    {
        "sync_admin_id": f"ADM{i:03d}",
        "user_id": "USR001",
        "environment": environment,
        "can_trigger_sync": True,
        "can_view_history": True,
        "is_active": True
    }
    for i, environment in enumerate(
        ENVIRONMENTS, 1
    )
]


# ==================================================
# SYNCHRONIZATION HISTORY
# ==================================================

sync_history = []

for environment in ENVIRONMENTS:

    for i in range(30):

        started_at = REFERENCE_TIME - timedelta(
            days=2 + i * 2,
            hours=random.randint(0, 12)
        )

        status = random.choices(
            ["Succeeded", "Failed", "Timed Out"],
            weights=[88, 8, 4]
        )[0]

        duration = (
            300 if status == "Timed Out"
            else random.randint(15, 180)
        )

        ended_at = started_at + timedelta(
            seconds=duration
        )

        succeeded = status == "Succeeded"

        before_count = random.randint(18, 28)

        added = random.randint(0, 4) if succeeded else 0
        removed = random.randint(0, 2) if succeeded else 0

        modified = (
            random.randint(0, 3)
            if succeeded else 0
        )

        after_count = (
            before_count + added - removed
            if succeeded else None
        )

        error_message = None

        if status == "Failed":
            error_message = random.choice([
                "Simulated pipeline execution failure.",
                "Simulated data validation failure.",
                "Simulated service unavailable."
            ])

        elif status == "Timed Out":
            error_message = (
                "Simulated monitoring timeout."
            )

        sync_history.append({
            "sync_id":
                f"SYNC{len(sync_history)+1:05d}",

            "pipeline_run_id":
                f"DEMO-RUN-{len(sync_history)+1:05d}",

            "environment": environment,
            "triggered_by": "USR001",

            "started_at": started_at.isoformat(),
            "ended_at": ended_at.isoformat(),
            "duration_seconds": duration,

            "status": status,

            "permissions_before": before_count,
            "permissions_after": after_count,

            "added_count": added,
            "removed_count": removed,
            "modified_count": modified,

            "unchanged_count":
                before_count - removed - modified
                if succeeded else None,

            "error_message": error_message,
            "requires_review": not succeeded
        })

sync_history.sort(
    key=lambda r: r["started_at"],
    reverse=True
)


# ==================================================
# FUNCTION DIAGNOSTICS
# ==================================================

functions = [
    "authenticateUser",
    "validateApplicationAccess",
    "getAccessibleReports",
    "verifyReportAccess",
    "getReportEmbedInfo",
    "renewReportSession",
    "getSyncStatus"
]

diagnostics = []

# Generate one linked diagnostic for each sync run.

for run in sync_history:

    succeeded = run["status"] == "Succeeded"

    diagnostics.append({
        "diagnostic_id":
            f"LOG{len(diagnostics)+1:06d}",

        "correlation_id": run["sync_id"],
        "sync_id": run["sync_id"],

        "timestamp": run["ended_at"],
        "environment": run["environment"],
        "function_name": "executeSynchronization",
        "user_id": run["triggered_by"],

        "level": "INFO" if succeeded else "ERROR",

        "status_code":
            200 if succeeded else
            504 if run["status"] == "Timed Out"
            else 500,

        "duration_ms":
            run["duration_seconds"] * 1000,

        "message":
            "Simulated synchronization completed."
            if succeeded else run["error_message"]
    })


# Generate general application events.

for i in range(600 - len(diagnostics)):

    function_name = random.choice(functions)
    environment = random.choice(ENVIRONMENTS)
    user = random.choice(users[:4])

    outcome = random.choices(
        ["Success", "Denied", "Error"],
        weights=[94, 4, 2]
    )[0]

    if outcome == "Denied":

        function_name = random.choice([
            "validateApplicationAccess",
            "verifyReportAccess"
        ])

        if function_name == "validateApplicationAccess":
            user = users[4]
        else:
            user = random.choice(users[2:4])

    status_code = {
        "Success": 200,
        "Denied": 403,
        "Error": 500
    }[outcome]

    level = {
        "Success": "INFO",
        "Denied": "WARN",
        "Error": "ERROR"
    }[outcome]

    message = {
        "Success": "Simulated operation completed.",
        "Denied": "Simulated access denied.",
        "Error": "Simulated application error."
    }[outcome]

    timestamp = REFERENCE_TIME - timedelta(
        days=random.randint(1, 60),
        seconds=random.randint(0, 86400)
    )

    diagnostics.append({
        "diagnostic_id":
            f"LOG{len(diagnostics)+1:06d}",

        "correlation_id": f"REQ{i+1:06d}",
        "sync_id": None,

        "timestamp": timestamp.isoformat(),
        "environment": environment,
        "function_name": function_name,
        "user_id": user["user_id"],

        "level": level,
        "status_code": status_code,

        "duration_ms":
            random.randint(20, 1800),

        "message": message
    })

diagnostics.sort(
    key=lambda r: r["timestamp"],
    reverse=True
)


# ==================================================
# EXPORT
# ==================================================

print("\nAPPLICATION DATA GENERATION")
print("=" * 55)

save("authorized_users.json", users)
save("reports.json", reports)
save("report_access.json", report_access)
save("sync_admins.json", sync_admins)
save("sync_history.json", sync_history)
save("function_diagnostics.json", diagnostics)

print("=" * 55)
print(f"Random seed: {SEED}")
print("Application data generation completed.")
