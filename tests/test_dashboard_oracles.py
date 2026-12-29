"""Independent KPI and filter regression oracles for the synthetic demo."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "streamlit_app.py"
ALL_CATS = ["Furniture", "Office Supplies", "Technology"]
ALL_MONTHS = [f"2025-{i:02}" for i in range(1, 13)]
BASE = ("317,475", "45,618.97", "3,939", "14.37%")


class DashboardOracleTests(unittest.TestCase):
    def setUp(self):
        self.app = AppTest.from_file(str(APP)).run(timeout=30)
        self.assertFalse(self.app.exception)

    def expect(self, n, values):
        self.assertFalse(self.app.exception)
        self.assertIn(f"Showing {n:,} of 720 generated transactions.", [x.value for x in self.app.caption])
        self.assertEqual(tuple(m.value for m in self.app.metric), values)

    def select(self, cats=None, months=None):
        if cats is not None:
            self.app.multiselect[0].set_value(cats)
        if months is not None:
            self.app.multiselect[1].set_value(months)
        self.app.run(timeout=30)
        self.assertFalse(self.app.exception)

    def test_initial_exact_kpis_and_provenance(self):
        self.expect(720, BASE)
        self.assertIn("Synthetic data only", self.app.warning[0].value)
        benchmark = "\n".join(x.value for x in self.app.markdown)
        self.assertIn("100,000", benchmark)
        self.assertIn("1.218 s", benchmark)
        self.assertIn("21,280 KiB", benchmark)
        self.assertIn("26 automated tests passed", benchmark)
        self.assertIn("32,768 filter combinations verified", benchmark)
        self.assertIn("LOCAL_DATA_GUIDE.md", benchmark)
        self.assertIn("Real-world problem & solution", [x.value for x in self.app.subheader])
        self.assertIn("Sales is not profit", benchmark)
        self.assertIn("Make reporting decision-ready", benchmark)
        self.assertIn("Business use:", benchmark)
        self.assertIn("/blob/main/project1_powerbi.pbix", benchmark)
        self.assertIn("/blob/main/REPORT_AUDIT.md", benchmark)
        self.assertIn("/blob/main/streamlit_app.py", benchmark)
        self.assertIn("/blob/main/sales_kpi.py", benchmark)
        self.assertIn("highest sales (114,890 demo units)", self.app.success[0].value)
        detail = self.app.dataframe[0].value
        self.assertEqual(int(detail.loc["Technology", "Sales"]), 114890)
        self.assertEqual(detail.loc["Technology", "Profit margin (%)"], 13.70)
        self.assertEqual(detail.loc["Office Supplies", "Profit margin (%)"], 15.48)
        self.assertTrue(any("original PBIX is preserved unchanged" in c.value for c in self.app.caption))
        self.assertTrue(any("not public Streamlit latency" in c.value for c in self.app.caption))

    def test_technology(self):
        self.select(cats=["Technology"])
        self.expect(246, ("114,890", "15,736.60", "1,332", "13.70%"))

    def test_office_and_technology(self):
        self.select(cats=["Office Supplies", "Technology"])
        self.expect(484, ("217,613", "31,636.22", "2,669", "14.54%"))

    def test_january_all_categories(self):
        self.select(months=["2025-01"])
        self.expect(69, ("34,636", "4,612.26", "393", "13.32%"))

    def test_category_month_intersection(self):
        self.select(cats=["Technology"], months=["2025-01"])
        self.expect(20, ("9,889", "1,919.05", "108", "19.41%"))

    def test_empty_categories(self):
        self.select(cats=[])
        self.assertIn("No matching", self.app.info[0].value)
        self.assertEqual(len(self.app.metric), 0)

    def test_empty_months(self):
        self.select(months=[])
        self.assertIn("No matching", self.app.info[0].value)
        self.assertEqual(len(self.app.metric), 0)

    def test_restore_after_empty(self):
        self.select(cats=[], months=[])
        self.assertIn("No matching", self.app.info[0].value)
        self.select(cats=ALL_CATS, months=ALL_MONTHS)
        self.expect(720, BASE)

    def test_all_months_reversed(self):
        self.select(months=list(reversed(ALL_MONTHS)))
        self.expect(720, BASE)

    def test_summary_download_available_only_with_matches(self):
        self.assertEqual([e.label for e in self.app.get("download_button")], ["Download category summary (CSV)"])
        self.select(cats=[])
        self.assertEqual(len(self.app.get("download_button")), 0)

    def test_repeat_fresh_session(self):
        first = tuple(m.value for m in self.app.metric)
        second = AppTest.from_file(str(APP)).run(timeout=30)
        self.assertFalse(second.exception)
        self.assertEqual(first, tuple(m.value for m in second.metric))


if __name__ == "__main__":
    unittest.main()
