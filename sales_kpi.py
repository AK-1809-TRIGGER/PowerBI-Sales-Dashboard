"""Local-only, cents-accurate retail CSV validation and KPI reporting."""
import argparse
import csv
from collections import defaultdict
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path
import re
import sys

FIELDS = ("order_id", "order_date", "category", "subcategory", "quantity", "sales", "cost")
MONEY = re.compile(r"[0-9]{1,10}(?:\.[0-9]{1,2})?\Z")
INTEGER = re.compile(r"[0-9]{1,9}\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
MAX_ROWS = 1_000_000

class DataQualityError(ValueError):
    """Invalid CSV shape, duplicate key or invalid domain value."""

def _fail(row, field):
    raise DataQualityError(f"Row {row}: invalid {field}")

def _text(value, row, field):
    value = value.strip()
    if not value or len(value) > 128 or not value.isprintable():
        _fail(row, field)
    return value

def _money(value, row, field):
    value = value.strip()
    if not MONEY.fullmatch(value):
        _fail(row, field)
    # Exact base-10 cents without floating-point arithmetic.
    whole, _, fraction = value.partition(".")
    return int(whole)*100 + int(fraction.ljust(2, "0") or "0")

def _quantity(value, row):
    value = value.strip()
    if not INTEGER.fullmatch(value):
        _fail(row, "quantity (nonnegative integer required)")
    return int(value)

def _month(value, row):
    value = value.strip()
    if not DATE.fullmatch(value):
        _fail(row, "order_date (YYYY-MM-DD required)")
    try:
        return date.fromisoformat(value).isoformat()[:7]
    except ValueError:
        _fail(row, "order_date (invalid date)")

def _bucket():
    # rows, quantity, sales in cents, cost in cents
    return [0, 0, 0, 0]

def _add(bucket, quantity, sales, cost):
    bucket[0] += 1
    bucket[1] += quantity
    bucket[2] += sales
    bucket[3] += cost

def _final(bucket):
    rows, quantity, sales, cost = bucket
    profit = sales - cost
    margin = None if not sales else str((Decimal(profit) * 100 / sales).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    return {"rows": rows, "quantity": quantity, "sales_cents": sales,
            "cost_cents": cost, "profit_cents": profit, "profit_margin_pct": margin}

def summarize_csv(stream):
    """Validate up to one million rows. Return aggregates only, no raw records.

    Raises DataQualityError on the first invalid row. No partial report emitted.
    Memory is bounded by unique IDs and group counters, not copies of source rows.
    """
    reader = csv.DictReader(stream, strict=True)
    try:
        header = reader.fieldnames
        if header is None or len(header) != len(FIELDS) or set(header) != set(FIELDS):
            raise DataQualityError("Header must contain each required column exactly once: " + ", ".join(FIELDS))
        total = _bucket()
        seen = set()
        categories, months, subcategories = (defaultdict(_bucket) for _ in range(3))
        for n, row in enumerate(reader, 2):
            if n - 1 > MAX_ROWS:
                raise DataQualityError(f"Input exceeds {MAX_ROWS:,} records")
            if None in row or any(value is None for value in row.values()):
                _fail(n, "record width")
            order_id = _text(row["order_id"], n, "order_id")
            if order_id in seen:
                _fail(n, "order_id (duplicate)")
            seen.add(order_id)
            month = _month(row["order_date"], n)
            category = _text(row["category"], n, "category")
            subcategory = _text(row["subcategory"], n, "subcategory")
            quantity = _quantity(row["quantity"], n)
            sales = _money(row["sales"], n, "sales")
            cost = _money(row["cost"], n, "cost")
            _add(total, quantity, sales, cost)
            _add(categories[category], quantity, sales, cost)
            _add(months[month], quantity, sales, cost)
            _add(subcategories[(category, subcategory)], quantity, sales, cost)
    except csv.Error as exc:
        raise DataQualityError(f"CSV parse error near record {reader.line_num}") from exc
    return {"totals": _final(total),
            "by_category": {k: _final(v) for k, v in sorted(categories.items())},
            "by_month": {k: _final(v) for k, v in sorted(months.items())},
            "by_subcategory": [{"category": c, "subcategory": s, **_final(v)}
                               for (c, s), v in sorted(subcategories.items())]}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path, help="Local UTF-8 CSV with required fields")
    args = parser.parse_args(argv)
    try:
        with args.csv_file.open("r", encoding="utf-8-sig", newline="") as stream:
            report = summarize_csv(stream)
    except (OSError, UnicodeError, DataQualityError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
