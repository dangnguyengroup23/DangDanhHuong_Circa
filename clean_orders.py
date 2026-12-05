import csv
import json
import sys
from pathlib import Path

RATES = {"VND": 1, "USD": 24500}


def process_orders(input_path):
    seen = set()
    clean = []
    excluded = []
    by_customer = {}

    with open(input_path, encoding="utf-8", newline="") as f:
        for row_num, row in enumerate(csv.DictReader(f), start=2):
            order_id = row["order_id"].strip()
            customer_id = row["customer_id"].strip()
            status = row["status"].strip()
            amount_str = row["amount"].strip()
            currency = row["currency"].strip()

            if order_id in seen:
                excluded.append({"row": row_num, "order_id": order_id, "reason": "DUPLICATE"})
                continue
            seen.add(order_id)

            if status != "COMPLETED":
                excluded.append({"row": row_num, "order_id": order_id, "reason": "STATUS"})
                continue

            if amount_str == "":
                excluded.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
                continue

            try:
                amount = int(amount_str)
            except ValueError:
                excluded.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
                continue

            if amount < 0:
                excluded.append({"row": row_num, "order_id": order_id, "reason": "NEGATIVE_AMOUNT"})
                continue

            if currency not in RATES:
                excluded.append({"row": row_num, "order_id": order_id, "reason": "CURRENCY"})
                continue

            revenue = amount * RATES[currency]
            clean.append({
                "order_id": order_id,
                "customer_id": customer_id,
                "revenue_vnd": revenue,
            })
            by_customer[customer_id] = by_customer.get(customer_id, 0) + revenue

    summary = {
        "valid_orders": len(clean),
        "revenue_vnd": sum(r["revenue_vnd"] for r in clean),
        "revenue_by_customer": dict(sorted(by_customer.items())),
    }
    return clean, excluded, summary


def write_outputs(clean, excluded, summary, out_dir):
    out_dir = Path(out_dir)

    with open(out_dir / "clean.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "customer_id", "revenue_vnd"], lineterminator="\n")
        w.writeheader()
        w.writerows(clean)

    with open(out_dir / "excluded.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row", "order_id", "reason"], lineterminator="\n")
        w.writeheader()
        w.writerows(excluded)

    with open(out_dir / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
        f.write("\n")


def main():
    base = Path(__file__).resolve().parent
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base / "orders.csv"
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else base

    clean, excluded, summary = process_orders(input_path)
    write_outputs(clean, excluded, summary, out_dir)


if __name__ == "__main__":
    main()
