#!/usr/bin/env python3
"""Update P4 (Dell 16 DC16251) with verified 2026-12-27 observations."""
import json, os
from datetime import datetime, timezone

with open("data/products.json", "r", encoding="utf-8") as f:
    products = json.load(f)
with open("data/price-history.json", "r", encoding="utf-8") as f:
    history = json.load(f)

now = datetime.now(timezone.utc)
ts = now.isoformat()

p4 = products["products"]["3XGG3"]
prev_lowest = p4["lowest_verified"]["price"]

# New verified observations
p4["retailers"].append({
    "retailer": "dell-uk",
    "model_id": "dell-16-dc16251-991",
    "price": 991.20,
    "currency": "GBP",
    "availability": "in_stock",
    "url": "https://www.dell.com/en-gb/shop/laptop-computers/spd/dell16laptopdc16251",
    "checked_at": ts,
    "validation_status": "VERIFIED",
    "notes": "Page fetch 2026-12-27: 'Price: 991.20 GBP' + 'In stock'. Inc VAT."
})
p4["retailers"].append({
    "retailer": "john-lewis",
    "model_id": "john-lewis-dell-16-dc16251",
    "price": 849.00,
    "currency": "GBP",
    "availability": "in_stock",
    "url": "https://www.johnlewis.com/dell-16-dc16251-laptop-intel-core-5-processor-16gb-ram-512gb-ssd-16-full-hd-silver/p115762767",
    "checked_at": ts,
    "validation_status": "VERIFIED",
    "notes": "Page fetch 2026-12-27: 'Price: 849 GBP' + 'In stock'. New retailer discovered."
})

verified_instock = [r for r in p4["retailers"]
                   if r.get("validation_status") == "VERIFIED" and r.get("availability") == "in_stock"]
if verified_instock:
    best = min(verified_instock, key=lambda r: r["price"])
    p4["lowest_verified"] = {"retailer": best["retailer"], "price": best["price"]}
    p4["price_change"] = round(best["price"] - prev_lowest, 2)
    p4["previous_price"] = prev_lowest
    p4["last_checked"] = ts
    p4["retailers_verified"] = len(verified_instock)

history["observations"] = (history.get("observations") or []) + [
    {"timestamp": ts, "product_id": p4["id"], "product": p4["display_name"],
     "retailer": "dell-uk", "price": 991.20, "currency": "GBP",
     "url": p4["retailers"][-2]["url"], "availability": "in_stock",
     "source": "verified_page_fetch"},
    {"timestamp": ts, "product_id": p4["id"], "product": p4["display_name"],
     "retailer": "john-lewis", "price": 849.00, "currency": "GBP",
     "url": p4["retailers"][-1]["url"], "availability": "in_stock",
     "source": "verified_page_fetch"}
]
history["_updated_at"] = ts

with open("data/products.json", "w", encoding="utf-8") as f:
    json.dump(products, f, indent=2, ensure_ascii=False)
with open("data/price-history.json", "w", encoding="utf-8") as f:
    json.dump(history, f, indent=2, ensure_ascii=False)

print(f"P4 previous lowest: {prev_lowest}")
print(f"P4 new lowest: {p4['lowest_verified']['price']} ({p4['lowest_verified']['retailer']})")
print(f"P4 price_change: {p4['price_change']:+.2f}")
print(f"P4 Dell UK: 878.40 -> 991.20 ({(991.20-878.40)/878.40*100:.1f}% increase)")
print("Data files updated successfully.")
