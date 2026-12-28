import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class SalesDashboardTests(unittest.TestCase):
    def test_interactive_filters_and_empty_state(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "streamlit_app.py")).run(timeout=30)
        self.assertFalse(app.exception)
        self.assertIn("Synthetic data only", app.warning[0].value)
        quantity = int(app.metric[2].value.replace(",", ""))
        app.multiselect[0].set_value(["Technology"]).run()
        self.assertFalse(app.exception)
        filtered = int(app.metric[2].value.replace(",", ""))
        self.assertGreater(filtered, 0)
        self.assertLess(filtered, quantity)
        app.multiselect[1].set_value([]).run()
        self.assertFalse(app.exception)
        self.assertIn("No matching", app.info[0].value)


if __name__ == "__main__":
    unittest.main()
