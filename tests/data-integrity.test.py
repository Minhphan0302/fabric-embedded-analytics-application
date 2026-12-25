import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"

EXPECTED = {
    "authorized_users": 5,
    "dim_asset": 480,
    "dim_category": 8,
    "dim_date": 730,
    "dim_property": 24,
    "dim_region": 4,
    "dim_vendor": 20,
    "fact_energy": 17520,
    "fact_finance": 576,
    "fact_maintenance": 3840,
    "fact_service_quality": 5595,
    "fact_work_order": 10000,
    "function_diagnostics": 600,
    "report_access": 69,
    "reports": 8,
    "sync_admins": 3,
    "sync_history": 90
}

DATASETS = {
    name: json.loads(
        (DATA / f"{name}.json").read_text()
    )
    for name in EXPECTED
}

PRIMARY_KEYS = {
    "authorized_users": "user_id",
    "dim_asset": "asset_id",
    "dim_category": "category_id",
    "dim_date": "date_key",
    "dim_property": "property_id",
    "dim_region": "region_id",
    "dim_vendor": "vendor_id",
    "fact_maintenance": "maintenance_id",
    "fact_work_order": "work_order_id",
    "function_diagnostics": "diagnostic_id",
    "report_access": "access_id",
    "reports": "report_id",
    "sync_history": "sync_id"
}

ENVIRONMENTS = {"DEV", "UAT", "PROD"}


class DataIntegrityTests(unittest.TestCase):

    def test_01_dataset_inventory(self):
        actual = {
            p.stem for p in DATA.glob("*.json")
        }

        self.assertEqual(actual, set(EXPECTED))

    def test_02_record_counts(self):
        for name, expected in EXPECTED.items():
            with self.subTest(dataset=name):
                self.assertEqual(
                    len(DATASETS[name]),
                    expected
                )

    def test_03_total_records(self):
        actual = sum(
            len(rows)
            for rows in DATASETS.values()
        )

        self.assertEqual(actual, 39572)

    def test_04_schema_consistency(self):
        for name, rows in DATASETS.items():
            with self.subTest(dataset=name):
                self.assertIsInstance(rows, list)
                self.assertGreater(len(rows), 0)

                expected = set(rows[0])

                for row in rows:
                    self.assertIsInstance(row, dict)
                    self.assertEqual(
                        set(row),
                        expected
                    )

    def test_05_primary_key_completeness(self):
        for name, key in PRIMARY_KEYS.items():
            with self.subTest(dataset=name, key=key):
                for row in DATASETS[name]:
                    self.assertIn(key, row)
                    self.assertIsNotNone(row[key])
                    self.assertNotEqual(row[key], "")

    def test_06_primary_key_uniqueness(self):
        for name, key in PRIMARY_KEYS.items():
            with self.subTest(dataset=name, key=key):
                values = [
                    row[key]
                    for row in DATASETS[name]
                ]

                self.assertEqual(
                    len(values),
                    len(set(values))
                )

    def test_07_referential_integrity(self):
        dimensions = {
            "property_id": "dim_property",
            "region_id": "dim_region",
            "asset_id": "dim_asset",
            "vendor_id": "dim_vendor",
            "category_id": "dim_category",
            "date_key": "dim_date",
            "work_order_id": "fact_work_order"
        }

        checked = 0

        for name, rows in DATASETS.items():
            for key, target in dimensions.items():
                if name == target:
                    continue

                if key not in rows[0]:
                    continue

                valid = {
                    row[key]
                    for row in DATASETS[target]
                }

                invalid = {
                    row[key]
                    for row in rows
                    if row[key] is not None
                    and row[key] not in valid
                }

                with self.subTest(
                    dataset=name,
                    foreign_key=key
                ):
                    self.assertEqual(
                        invalid,
                        set()
                    )

                checked += 1

        self.assertGreater(checked, 0)
        print(f"\nForeign-key relationships checked: {checked}")

    def test_08_permission_references(self):
        users = {
            r["user_id"]
            for r in DATASETS["authorized_users"]
        }

        reports = {
            r["report_id"]
            for r in DATASETS["reports"]
        }

        for row in DATASETS["report_access"]:
            self.assertIn(row["user_id"], users)
            self.assertIn(row["report_id"], reports)

        for row in DATASETS["sync_admins"]:
            self.assertIn(row["user_id"], users)

    def test_09_environment_values(self):
        for name, rows in DATASETS.items():
            if "environment" not in rows[0]:
                continue

            with self.subTest(dataset=name):
                values = {
                    row["environment"]
                    for row in rows
                }

                self.assertTrue(
                    values.issubset(ENVIRONMENTS)
                )

    def test_10_boolean_flags(self):
        fields = {
            "authorized_users": [
                "is_active",
                "is_authorized"
            ],
            "reports": ["is_active"],
            "report_access": ["is_active"],
            "sync_admins": [
                "is_active",
                "can_trigger_sync"
            ]
        }

        for name, keys in fields.items():
            for row in DATASETS[name]:
                for key in keys:
                    with self.subTest(
                        dataset=name,
                        field=key
                    ):
                        self.assertIsInstance(
                            row[key],
                            bool
                        )

    def test_11_permission_uniqueness(self):
        keys = [
            (
                row["environment"],
                row["user_id"],
                row["report_id"]
            )
            for row in DATASETS["report_access"]
        ]

        self.assertEqual(
            len(keys),
            len(set(keys))
        )

    def test_12_permission_matrix(self):
        expected = {
            "USR001": 8,
            "USR002": 8,
            "USR003": 5,
            "USR004": 2,
            "USR005": 0
        }

        active_reports = {
            r["report_id"]
            for r in DATASETS["reports"]
            if r["is_active"]
        }

        for env in ENVIRONMENTS:
            for user in DATASETS["authorized_users"]:
                uid = user["user_id"]

                allowed = {
                    r["report_id"]
                    for r in DATASETS["report_access"]
                    if r["environment"] == env
                    and r["user_id"] == uid
                    and r["is_active"]
                    and r["permission"] == "View"
                    and r["report_id"] in active_reports
                    and user["is_active"]
                    and user["is_authorized"]
                }

                with self.subTest(
                    environment=env,
                    user=uid
                ):
                    self.assertEqual(
                        len(allowed),
                        expected[uid]
                    )

    def test_13_sync_admin_permissions(self):
        for env in ENVIRONMENTS:
            admins = {
                row["user_id"]
                for row in DATASETS["sync_admins"]
                if row["environment"] == env
                and row["is_active"]
                and row["can_trigger_sync"]
            }

            with self.subTest(environment=env):
                self.assertEqual(
                    admins,
                    {"USR001"}
                )


if __name__ == "__main__":
    print("\n========== DATASET INVENTORY ==========")

    for name, rows in DATASETS.items():
        print(f"{name:<25} {len(rows):>8,}")

    print(
        f"{'TOTAL':<25} "
        f"{sum(map(len, DATASETS.values())):>8,}"
    )

    unittest.main(verbosity=2)
