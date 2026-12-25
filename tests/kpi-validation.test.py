import sys
import unittest
import math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "helpers"))

from kpi_reference import calculate, D


class KPIValidationTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.baseline = calculate()

    def assertMetric(self, actual, expected):
        self.assertAlmostEqual(actual, expected, places=5)

    def test_01_dashboard_inventory(self):
        self.assertEqual(len(self.baseline), 8)
        self.assertEqual(
            sum(map(len, self.baseline.values())), 69
        )

    def test_02_global_work_order_baseline(self):
        k = self.baseline["Work Order Intelligence"]

        self.assertEqual(k["Total work orders"], 10000)
        self.assertEqual(k["Completed orders"], 7722)
        self.assertEqual(k["Active backlog"], 1984)
        self.assertMetric(k["Completion rate"], 77.22)
        self.assertMetric(k["SLA compliance"], 52.849003)
        self.assertMetric(k["Average lead time"], 79.123546)
        self.assertMetric(k["Total cost"], 9753891.49)

    def test_03_global_asset_baseline(self):
        k = self.baseline["Asset Health & Reliability"]

        self.assertEqual(k["Total assets"], 480)
        self.assertEqual(k["Healthy assets"], 331)
        self.assertEqual(k["Assets requiring attention"], 149)
        self.assertMetric(k["Healthy asset rate"], 68.958333)

    def test_04_global_maintenance_baseline(self):
        k = self.baseline["Maintenance Planning"]

        self.assertEqual(k["Scheduled maintenance"], 3840)
        self.assertEqual(k["Completed maintenance"], 3364)
        self.assertEqual(k["Outstanding tasks"], 476)
        self.assertMetric(k["Completion rate"], 87.604167)
        self.assertMetric(k["On-time compliance"], 24.167658)
        self.assertMetric(k["Actual cost"], 1524836.67)

    def test_05_global_financial_baseline(self):
        k = self.baseline["Financial & Cost Control"]

        self.assertMetric(k["Total budget"], 30486208.19)
        self.assertMetric(k["Actual spending"], 29783527.22)
        self.assertMetric(k["Budget variance"], -702680.97)
        self.assertMetric(k["Budget utilization"], 97.695086)

    def test_06_global_energy_baseline(self):
        k = self.baseline["Energy & Carbon Insights"]

        self.assertMetric(k["Electricity (MWh)"], 89914.05512)
        self.assertMetric(k["Water (m3)"], 1193527.86)
        self.assertMetric(k["Carbon (tCO2e)"], 40461.32658)
        self.assertMetric(k["Utilities cost"], 14919339.34)

    def test_07_global_supplier_baseline(self):
        k = self.baseline["Supplier Performance"]

        self.assertEqual(k["Active suppliers"], 20)
        self.assertEqual(k["Assigned work orders"], 10000)
        self.assertMetric(k["Completion rate"], 77.22)

    def test_08_global_service_baseline(self):
        k = self.baseline["Service Experience"]

        self.assertEqual(k["Total feedback"], 5595)
        self.assertEqual(k["Total complaints"], 1002)
        self.assertEqual(k["Positive ratings"], 3338)
        self.assertEqual(k["Negative ratings"], 1002)
        self.assertMetric(k["Feedback coverage"], 72.455322)

    def test_09_cross_dashboard_reconciliation(self):
        d = self.baseline
        o = d["Portfolio Overview"]
        w = d["Work Order Intelligence"]
        a = d["Asset Health & Reliability"]
        m = d["Maintenance Planning"]
        f = d["Financial & Cost Control"]
        e = d["Energy & Carbon Insights"]
        s = d["Supplier Performance"]
        q = d["Service Experience"]

        pairs = [
            (o["Managed assets"], a["Total assets"]),
            (o["Good condition"], a["Healthy asset rate"]),
            (o["Work orders"], w["Total work orders"]),
            (o["SLA compliance"], w["SLA compliance"]),
            (o["Maintenance on time"], m["On-time compliance"]),
            (o["Actual spending"], f["Actual spending"]),
            (o["Budget utilization"], f["Budget utilization"]),
            (o["Electricity (MWh)"], e["Electricity (MWh)"]),
            (o["Carbon (tCO2e)"], e["Carbon (tCO2e)"]),
            (o["Suppliers with work orders"], s["Active suppliers"]),
            (o["Average rating"], q["Average rating"]),
            (o["Customer satisfaction"], q["Customer satisfaction"]),
            (w["Total cost"], s["Total supplier cost"]),
            (a["Maintenance cost"], m["Actual cost"]),
            (w["Total cost"], f["Work orders cost"]),
            (m["Actual cost"], f["Maintenance cost"]),
        ]

        for i, (actual, expected) in enumerate(pairs):
            with self.subTest(metric=i):
                self.assertMetric(actual, expected)

    def test_10_business_rules(self):
        d = self.baseline
        a = d["Asset Health & Reliability"]
        m = d["Maintenance Planning"]
        f = d["Financial & Cost Control"]
        e = d["Energy & Carbon Insights"]

        self.assertEqual(
            a["Healthy assets"] + a["Assets requiring attention"],
            a["Total assets"]
        )

        self.assertEqual(
            m["Completed maintenance"] + m["Outstanding tasks"],
            m["Scheduled maintenance"]
        )

        self.assertMetric(
            m["Actual cost"] - m["Estimated cost"],
            m["Cost variance"]
        )

        self.assertMetric(
            f["Actual spending"] - f["Total budget"],
            f["Budget variance"]
        )

        self.assertMetric(
            e["Electricity cost"] + e["Water cost"],
            e["Utilities cost"]
        )

    def test_11_region_partition(self):
        regions = [
            r["region_id"] for r in D["dim_region"]
        ]

        results = [calculate(region=r) for r in regions]

        for report, metric in [
            ("Portfolio Overview", "Managed properties"),
            ("Portfolio Overview", "Managed assets"),
            ("Work Order Intelligence", "Total work orders"),
            ("Financial & Cost Control", "Actual spending"),
            ("Energy & Carbon Insights", "Electricity (MWh)"),
            ("Service Experience", "Total feedback"),
        ]:
            with self.subTest(metric=metric):
                self.assertMetric(
                    sum(r[report][metric] for r in results),
                    self.baseline[report][metric]
                )

    def test_12_property_partition(self):
        results = [
            calculate(property_id=p["property_id"])
            for p in D["dim_property"]
        ]

        self.assertEqual(
            sum(r["Portfolio Overview"]["Managed properties"]
                for r in results),
            24
        )

        self.assertEqual(
            sum(r["Work Order Intelligence"]["Total work orders"]
                for r in results),
            10000
        )

    def test_13_year_partition(self):
        years = sorted({
            str(r["date_key"])[:4]
            for r in D["fact_work_order"]
        })

        results = [calculate(year=y) for y in years]

        self.assertEqual(
            sum(r["Work Order Intelligence"]["Total work orders"]
                for r in results),
            10000
        )

        for r in results:
            self.assertEqual(
                r["Portfolio Overview"]["Managed assets"], 480
            )
            self.assertEqual(
                r["Portfolio Overview"]["Managed properties"], 24
            )

    def test_14_combined_filter_context(self):
        p = D["dim_property"][0]

        year = str(D["fact_work_order"][0]["date_key"])[:4]

        result = calculate(
            region=p["region_id"],
            property_id=p["property_id"],
            year=year
        )

        expected = sum(
            r["property_id"] == p["property_id"]
            and str(r["date_key"]).startswith(year)
            for r in D["fact_work_order"]
        )

        self.assertEqual(
            result["Work Order Intelligence"]["Total work orders"],
            expected
        )

        self.assertEqual(
            result["Portfolio Overview"]["Managed properties"], 1
        )

    def test_15_empty_context(self):
        result = calculate(property_id="NONEXISTENT_PROPERTY")

        self.assertEqual(
            result["Work Order Intelligence"]["Total work orders"], 0
        )

        self.assertIsNone(
            result["Work Order Intelligence"]["Completion rate"]
        )

        self.assertIsNone(
            result["Financial & Cost Control"]["Budget utilization"]
        )

        for metrics in result.values():
            for value in metrics.values():
                if value is not None:
                    self.assertTrue(math.isfinite(value))

    def test_16_known_utilities_discrepancy(self):
        finance = self.baseline["Financial & Cost Control"]
        energy = self.baseline["Energy & Carbon Insights"]

        difference = (
            energy["Utilities cost"] - finance["Utilities cost"]
        )

        print(
            f"\nKnown synthetic data discrepancy: "
            f"Utilities cost difference = ${difference:,.2f}"
        )

        self.assertMetric(difference, 7963253.24)


if __name__ == "__main__":
    unittest.main(verbosity=2)
