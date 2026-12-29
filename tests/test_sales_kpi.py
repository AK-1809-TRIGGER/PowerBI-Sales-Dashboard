import io
import unittest
import json
import subprocess
import sys
from pathlib import Path
import tempfile
from sales_kpi import DataQualityError, summarize_csv
HEADER = "order_id,order_date,category,subcategory,quantity,sales,cost\n"
A = "A,2025-12-31,Technology,Accessories,2,10.10,7.00\n"
B = "B,2025-01-01,Office Supplies,Paper,1,30.00,33.00\n"
C = "C,2025-01-10,Technology,Accessories,3,0,1.00\n"

class LocalRetailTests(unittest.TestCase):
    def summarize(self, rows, header=HEADER):
        return summarize_csv(io.StringIO(header + rows))
    def test_cents_weighted_margin_profit_and_totals(self):
        expected = {"rows": 3, "quantity": 6, "sales_cents": 4010,
                    "cost_cents": 4100, "profit_cents": -90, "profit_margin_pct": "-2.24"}
        self.assertEqual(self.summarize(A+B+C)["totals"], expected)
    def test_group_identity_and_chronological_months(self):
        r=self.summarize(A+B+C)
        self.assertEqual(list(r["by_month"]), ["2025-01","2025-12"])
        self.assertEqual(r["by_month"]["2025-01"]["profit_cents"],-400)
        self.assertEqual(r["by_category"]["Technology"]["profit_cents"],210)
        self.assertEqual(sum(x["rows"] for x in r["by_subcategory"]),3)
        self.assertEqual(sum(x["sales_cents"] for x in r["by_category"].values()),4010)
    def test_zero_sales_undefined_margin(self):
        self.assertIsNone(self.summarize(C)["totals"]["profit_margin_pct"])
        self.assertEqual(self.summarize(C)["totals"]["profit_cents"],-100)
    def test_empty_valid_csv(self):
        r=self.summarize("")
        self.assertEqual(r["totals"]["rows"],0)
        self.assertEqual(r["totals"]["sales_cents"],0)
        self.assertIsNone(r["totals"]["profit_margin_pct"])
        self.assertEqual(r["by_month"],{})
    def test_reorder_headers(self):
        h="cost,sales,quantity,subcategory,category,order_date,order_id\n"
        self.assertEqual(self.summarize("7.00,10.10,2,Accessories,Technology,2025-12-31,A\n",h),self.summarize(A))
    def test_duplicate_order_id_stripped(self):
        with self.assertRaisesRegex(DataQualityError,"duplicate"):
            self.summarize(A+A.replace("A,"," A ,",1))
    def test_wrong_width_and_headers(self):
        for h,d in [(HEADER,"A,2025-01-01,Technology,Accessories,2,10\n"),(HEADER,A.rstrip()+",extra\n"),(HEADER.replace("cost","sales"),A),(HEADER.replace("cost","extra"),A)]:
            with self.subTest(header=h,data=d):
                with self.assertRaises(DataQualityError): self.summarize(d,h)
    def test_invalid_dates_missing_text(self):
        for a in [A.replace("2025-12-31","2025-02-30"),A.replace("2025-12-31","20251231"),A.replace("Technology"," "),A.replace("A,",",",1)]:
            with self.subTest(data=a):
                with self.assertRaises(DataQualityError): self.summarize(a)
    def test_invalid_money(self):
        for m in ["NaN","Infinity","-0.01","0.001","1e5","10000000000",""]:
            with self.subTest(money=m):
                with self.assertRaises(DataQualityError): self.summarize(A.replace("10.10",m))
    def test_invalid_quantity(self):
        for q in ["-1","1.5","NaN","1000000000"]:
            with self.subTest(q=q):
                with self.assertRaises(DataQualityError): self.summarize(A.replace(",2,",f",{q},"))
    def test_malformed_quoted_csv(self):
        with self.assertRaises(DataQualityError): self.summarize('"unterminated')
    def test_report_excludes_order_ids_and_category_context(self):
        r=self.summarize(A.replace("A,","SECRET-ID,",1)+B.replace("Paper","Accessories"))
        self.assertNotIn("SECRET-ID",str(r))
        self.assertEqual(len(r["by_subcategory"]),2)
    def test_cli_example_matches_committed_json(self):
        root = Path(__file__).resolve().parents[1]
        proc = subprocess.run([sys.executable, str(root/"sales_kpi.py"), str(root/"examples/sample_orders.csv")], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), json.loads((root/"examples/sample_summary.json").read_text()))
    def test_cli_invalid_returns_no_report(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"invalid.csv"; path.write_text(HEADER + A + A)
            proc = subprocess.run([sys.executable, str(root/"sales_kpi.py"), str(path)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        self.assertIn("duplicate", proc.stderr)

if __name__=="__main__": unittest.main()
