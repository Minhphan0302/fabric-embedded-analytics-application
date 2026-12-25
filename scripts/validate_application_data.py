import json
from pathlib import Path
from collections import Counter
from datetime import datetime
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"

ENVIRONMENTS = {"DEV", "UAT", "PROD"}


def load(name):
    return json.loads(
        (DATA / name).read_text(encoding="utf-8")
    )


def unique(rows, key):
    return len({r[key] for r in rows}) == len(rows)


users = load("authorized_users.json")
reports = load("reports.json")
access = load("report_access.json")
admins = load("sync_admins.json")
history = load("sync_history.json")
logs = load("function_diagnostics.json")

user_map = {
    r["user_id"]: r for r in users
}

report_ids = {
    r["report_id"] for r in reports
}

sync_map = {
    r["sync_id"]: r for r in history
}

admin_scope = {
    (r["user_id"], r["environment"])
    for r in admins
    if r["is_active"] and r["can_trigger_sync"]
}

expected_permissions = {
    "USR001": 8,
    "USR002": 8,
    "USR003": 5,
    "USR004": 2,
    "USR005": 0
}

checks = {

    "Expected demo user volume":
        len(users) == 5,

    "Unique user IDs":
        unique(users, "user_id"),

    "Unique user emails":
        unique(users, "email"),

    "Synthetic email addresses":
        all(
            r["email"].endswith("@example.com")
            for r in users
        ),

    "Expected report volume":
        len(reports) == 8,

    "Unique report IDs":
        unique(reports, "report_id"),

    "Unique report slugs":
        unique(reports, "slug"),

    "Expected permission volume":
        len(access) == 69,

    "Unique permission IDs":
        unique(access, "access_id"),

    "Valid permission users":
        all(
            r["user_id"] in user_map
            for r in access
        ),

    "Valid permission reports":
        all(
            r["report_id"] in report_ids
            for r in access
        ),

    "Valid permission environments":
        all(
            r["environment"] in ENVIRONMENTS
            for r in access
        ),

    "No unauthorized user permissions":
        all(
            user_map[r["user_id"]]["is_authorized"]
            for r in access
        ),

    "Unique permission mapping":
        len({
            (
                r["user_id"],
                r["report_id"],
                r["environment"]
            )
            for r in access
        }) == len(access),

    "Expected role permission matrix":
        all(
            sum(
                r["user_id"] == user_id
                and r["environment"] == environment
                and r["is_active"]
                for r in access
            ) == expected_count
            for user_id, expected_count
                in expected_permissions.items()
            for environment in ENVIRONMENTS
        ),

    "Expected sync administrator volume":
        len(admins) == 3,

    "Unique sync administrator IDs":
        unique(admins, "sync_admin_id"),

    "Valid sync administrators":
        all(
            r["user_id"] in user_map
            and user_map[r["user_id"]]["is_authorized"]
            and user_map[r["user_id"]]["role"]
                == "System Administrator"
            and r["environment"] in ENVIRONMENTS
            for r in admins
        ),

    "Expected sync history volume":
        len(history) == 90,

    "Unique sync execution IDs":
        unique(history, "sync_id"),

    "Unique pipeline run IDs":
        unique(history, "pipeline_run_id"),

    "Authorized sync execution":
        all(
            (
                r["triggered_by"],
                r["environment"]
            ) in admin_scope
            for r in history
        ),

    "Valid synchronization timestamps":
        all(
            datetime.fromisoformat(r["ended_at"])
            >= datetime.fromisoformat(r["started_at"])
            for r in history
        ),

    "Valid synchronization duration":
        all(
            (
                datetime.fromisoformat(r["ended_at"])
                - datetime.fromisoformat(r["started_at"])
            ).total_seconds()
            == r["duration_seconds"]
            for r in history
        ),

    "Valid permission change calculation":
        all(
            r["permissions_after"] ==
                r["permissions_before"]
                + r["added_count"]
                - r["removed_count"]
            and r["unchanged_count"] ==
                r["permissions_before"]
                - r["removed_count"]
                - r["modified_count"]
            and r["unchanged_count"] >= 0
            for r in history
            if r["status"] == "Succeeded"
        ),

    "Valid synchronization failure state":
        all(
            r["error_message"] is not None
            and r["requires_review"]
            and r["permissions_after"] is None
            for r in history
            if r["status"] != "Succeeded"
        ),

    "Expected diagnostics volume":
        len(logs) == 600,

    "Unique diagnostic IDs":
        unique(logs, "diagnostic_id"),

    "Valid diagnostic users":
        all(
            r["user_id"] in user_map
            for r in logs
        ),

    "Valid diagnostic environments":
        all(
            r["environment"] in ENVIRONMENTS
            for r in logs
        ),

    "Valid diagnostic severity":
        all(
            r["level"] in {"INFO", "WARN", "ERROR"}
            for r in logs
        ),

    "Valid diagnostic duration":
        all(
            r["duration_ms"] >= 0
            for r in logs
        ),

    "Valid diagnostic status and severity":
        all(
            r["level"] == (
                "ERROR" if r["status_code"] >= 500
                else "WARN" if r["status_code"] >= 400
                else "INFO"
            )
            for r in logs
        ),

    "Valid diagnostic synchronization links":
        all(
            r["sync_id"] is None
            or (
                r["sync_id"] in sync_map
                and r["environment"] ==
                    sync_map[r["sync_id"]]["environment"]
                and r["user_id"] ==
                    sync_map[r["sync_id"]]["triggered_by"]
            )
            for r in logs
        ),

    "Every sync execution has diagnostics":
        {
            r["sync_id"]
            for r in logs
            if r["sync_id"] is not None
        } == set(sync_map)
}

print("\nAPPLICATION DATA VALIDATION")
print("=" * 70)

for name, passed in checks.items():
    print(f"{name:<60} {'PASS' if passed else 'FAIL'}")

print("\nREPORT ACCESS SUMMARY")
print("=" * 70)

for user in users:

    counts = Counter(
        r["environment"]
        for r in access
        if r["user_id"] == user["user_id"]
    )

    print(
        f"{user['role']:<25}"
        f" DEV={counts['DEV']}"
        f" UAT={counts['UAT']}"
        f" PROD={counts['PROD']}"
    )

print("\nSYNCHRONIZATION SUMMARY")
print("=" * 70)

for status, count in Counter(
    r["status"] for r in history
).items():
    print(f"{status:<25} {count:>8}")

succeeded = sum(
    r["status"] == "Succeeded"
    for r in history
)

print(
    f"Sync success rate: "
    f"{succeeded / len(history):.2%}"
)

print(
    f"Average sync duration: "
    f"{mean(r['duration_seconds'] for r in history):.2f}s"
)

print("\nDIAGNOSTICS SUMMARY")
print("=" * 70)

for level, count in Counter(
    r["level"] for r in logs
).items():
    print(f"{level:<25} {count:>8}")

print(
    f"Average response time: "
    f"{mean(r['duration_ms'] for r in logs):.2f}ms"
)

print("\nVALIDATION SUMMARY")
print("=" * 70)

print(f"Passed: {sum(checks.values())}/{len(checks)}")

if not all(checks.values()):
    raise SystemExit("Application data validation failed.")

print("All application data quality checks passed.")
