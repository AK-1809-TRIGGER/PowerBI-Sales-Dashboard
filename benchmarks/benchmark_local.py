"""Generate 100k synthetic orders and verify/timestamp local KPI processing."""
import csv, json, resource, sys, tempfile, time
from pathlib import Path
from sales_kpi import summarize_csv

def main():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"orders.csv"
        expected=[0,0,0]
        with path.open("w",newline="",encoding="utf-8") as f:
            w=csv.writer(f)
            w.writerow(["order_id","order_date","category","subcategory","quantity","sales","cost"])
            for i in range(100_000):
                qty=i%10+1; sales=qty*(1000+i%200); cost=sales*73//100
                expected[0]+=qty; expected[1]+=sales; expected[2]+=cost
                w.writerow([f"ORD-{i:06}",f"2025-{i%12+1:02}-{i%28+1:02}",f"Category {i%3}",f"Subcategory {i%9}",qty,f"{sales//100}.{sales%100:02}",f"{cost//100}.{cost%100:02}"])
        start=time.perf_counter()
        with path.open(encoding="utf-8",newline="") as stream:
            report=summarize_csv(stream)
        elapsed=time.perf_counter()-start
        t=report["totals"]
        assert (t["quantity"],t["sales_cents"],t["cost_cents"])==tuple(expected)
        assert t["profit_cents"]==expected[1]-expected[2]
        print(json.dumps({"result":"pass","rows":t["rows"],"file_bytes":path.stat().st_size,"quantity":t["quantity"],"sales_cents":t["sales_cents"],"cost_cents":t["cost_cents"],"profit_cents":t["profit_cents"],"margin_pct":t["profit_margin_pct"],"seconds":round(elapsed,4),"peak_rss_kib":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss if sys.platform.startswith("linux") else None}))
if __name__=="__main__":
    main()
