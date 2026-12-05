import json
import sys

MAX_AMOUNT = 1_000_000_000
DISCOUNT_THRESHOLD = 500_000
DISCOUNT_RATE = 8
MAX_DISCOUNT = 90_000
FREE_SHIPPING_THRESHOLD = 1_050_000


def is_valid_amount(value, max_value=MAX_AMOUNT):
    return type(value) is int and 0 <= value <= max_value


def solve(item):
    if not isinstance(item, dict):
        return {"id": None, "error": "INVALID_INPUT"}

    item_id = item.get("id")
    subtotal = item.get("subtotal")
    shipping = item.get("shipping")
    eligible = item.get("eligible")

    if (
        not is_valid_amount(subtotal)
        or not is_valid_amount(shipping)
        or not is_valid_amount(eligible, max_value=subtotal)
    ):
        return {"id": item_id, "error": "INVALID_INPUT"}

    if eligible > DISCOUNT_THRESHOLD:
        automatic_discount = min((eligible * DISCOUNT_RATE) // 100, MAX_DISCOUNT)
    else:
        automatic_discount = 0

    voucher_discount = 0
    final_shipping = 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping
    total = subtotal - automatic_discount - voucher_discount + final_shipping

    return {
        "id": item_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": final_shipping,
        "total": total,
    }


def main():
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)

    result = [solve(item) for item in rows]
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
