#!/usr/bin/env python3
"""
Price Radar daily check - 2026-12-25
Updates data/products.json and data/price-history.json with new observations,
recalculates aggregates, saves files.
"""

import json
import os
from datetime import datetime, timezone

NOW = "2026-12-25T23:23:00+00:00"

# ============================================================
# OBSERVATIONS: Verified price checks from today's run
# ============================================================

OBSERVATIONS = [
    # ---- P1: ASUS Vivobook AI 16in (90NB15F1-M00A60 / M1607KA-MB148W) ----
    # ASUS UK Store: price unchanged from stored (£549.99)
    {
        "manufacturer_part_number": "90NB15F1-M00A60",
        "product_id": "asus-vivobook-16-m1607ka-mb148w",
        "product": "ASUS Vivobook AI 16in Ryzen 5 16GB 512GB Laptop - Blue",
        "retailer": "ASUS UK Store",
        "retailer_slug": "asus-uk-store",
        "retailer_product_id": "90NB15F1-M00A60",
        "price": 549.99,
        "currency": "GBP",
        "list_price": None,
        "price_type": "standard",
        "availability": "in_stock",
        "verification_status": "VERIFIED",
        "verification_method": "direct_page_fetch",
        "verification_source": "https://uk.store.asus.com/asus-vivobook-16-m1607ka-copilot-plus-pc.html",
        "product_url": "https://uk.store.asus.com/asus-vivobook-16-m1607ka-copilot-plus-pc.html",
        "evidence": "ASUS UK store product page: ASUS Vivobook 16 M1607KA-Copilot+ PC (90NB15F1-M00A60) at £549.99, in stock. Price unchanged from 2026-12-22 check.",
        "first_observation_for_product": False,
    },

    # ---- P2: ASUS Vivobook M160 16in (90NB10R2-M01820 / M1605YA-MB601W) ----
    # ASUS UK Store: price INCREASED from £499.99 to £549.99
    {
        "manufacturer_part_number": "90NB10R2-M01820",
        "product_id": "asus-vivobook-16-m1605ya-mb601w",
        "product": "ASUS Vivobook M160 16in R5 16GB 512GB Laptop - Silver",
        "retailer": "ASUS UK Store",
        "retailer_slug": "asus-uk-store",
        "retailer_product_id": "90NB10R2-M01820",
        "price": 549.99,
        "currency": "GBP",
        "list_price": 599.99,
        "price_type": "standard",
        "availability": "in_stock",
        "verification_status": "VERIFIED",
        "verification_method": "direct_page_fetch",
        "verification_source": "https://uk.store.asus.com/asus-vivobook-16-m1605-224091453-90nb10r2-m01820.html",
        "product_url": "https://uk.store.asus.com/asus-vivobook-16-m1605-224091453-90nb10r2-m01820.html",
        "evidence": "ASUS UK store product page: ASUS Vivobook 16 M1605 (90NB10R2-M01820) now shows Special Price £549.99 (was £499.99 on 2026-12-22). Regular Price £599.99. In stock.",
        "first_observation_for_product": False,
    },
]


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def generate_obs_id(mpn, retailer_slug):
    date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"obs_{date_str}_{mpn.lower().replace(' ', '_').replace('-', '_')}_{retailer_slug}"


def compute_lowest_verified(product):
    """Recompute lowest_verified from retailers with VERIFIED status and in_stock/purchasable."""
    verified_prices = []
    for retailer_slug, retailer_data in product.get('retailers', {}).items():
        if (retailer_data.get('verification_status') == 'VERIFIED' and
            retailer_data.get('availability') in ('in_stock',) and
            retailer_data.get('price') is not None and
            retailer_data.get('price_type') == 'standard'):
            verified_prices.append({
                'price': retailer_data['price'],
                'retailer_slug': retailer_slug,
                'product_url': retailer_data.get('product_url', ''),
            })
    if not verified_prices:
        return {
            'price': None,
            'currency': 'GBP',
            'retailer_slug': None,
            'product_url': '',
            'retailers_checked': len(product.get('retailers', {})),
            'retailers_verified': 0,
            'retailers_verified_and_purchasable': 0,
            'computed_at': NOW,
        }
    lowest = min(verified_prices, key=lambda x: x['price'])
    return {
        'price': lowest['price'],
        'currency': 'GBP',
        'retailer_slug': lowest['retailer_slug'],
        'product_url': lowest['product_url'],
        'retailers_checked': len(product.get('retailers', {})),
        'retailers_verified': sum(1 for r in product.get('retailers', {}).values() if r.get('verification_status') == 'VERIFIED'),
        'retailers_verified_and_purchasable': sum(1 for r in product.get('retailers', {}).values()
            if r.get('verification_status') == 'VERIFIED' and r.get('availability') == 'in_stock' and r.get('price') is not None and r.get('price_type') == 'standard'),
        'computed_at': NOW,
    }


def main():
    # Load current state
    products = load_json('data/products.json')
    price_history = load_json('data/price-history.json')

    # Track changes for reporting
    price_changes = []
    new_observations = []

    # Process each observation
    for obs in OBSERVATIONS:
        mpn = obs['manufacturer_part_number']
        retailer_slug = obs['retailer_slug']

        if mpn not in products['products']:
            print(f"WARNING: MPN {mpn} not in products.json, skipping")
            continue

        product = products['products'][mpn]

        # Ensure retailers dict exists
        if 'retailers' not in product:
            product['retailers'] = {}

        # Get previous retailer data
        prev_retailer = product['retailers'].get(retailer_slug, {})
        prev_price = prev_retailer.get('price')
        prev_availability = prev_retailer.get('availability')
        prev_verified = prev_retailer.get('verification_status')

        # Update retailer data
        retailer_update = {
            'price': obs['price'],
            'currency': obs['currency'],
            'list_price': obs.get('list_price'),
            'price_type': obs.get('price_type', 'standard'),
            'availability': obs['availability'],
            'last_verified': NOW if obs['verification_status'] == 'VERIFIED' else prev_retailer.get('last_verified'),
            'verification_status': obs['verification_status'],
            'verification_method': obs['verification_method'],
            'verification_source': obs['verification_source'],
            'product_url': obs['product_url'],
            'evidence': obs['evidence'],
            'checked_at': NOW,
        }

        # Preserve block_reason if existed
        if 'block_reason' in prev_retailer:
            retailer_update['block_reason'] = prev_retailer['block_reason']

        product['retailers'][retailer_slug] = retailer_update

        # Detect changes
        if prev_price is not None and obs['price'] is not None and prev_price != obs['price']:
            change = obs['price'] - prev_price
            change_pct = (change / prev_price * 100) if prev_price > 0 else 0
            price_changes.append({
                'mpn': mpn,
                'product': obs['product'],
                'retailer': obs['retailer'],
                'retailer_slug': retailer_slug,
                'previous_price': prev_price,
                'new_price': obs['price'],
                'change': change,
                'change_percent': round(change_pct, 1),
                'type': 'price_decrease' if change < 0 else 'price_increase',
            })

        if prev_availability != obs['availability']:
            price_changes.append({
                'mpn': mpn,
                'product': obs['product'],
                'retailer': obs['retailer'],
                'retailer_slug': retailer_slug,
                'type': 'availability_change',
                'previous_availability': prev_availability,
                'new_availability': obs['availability'],
            })

        # Append to price history
        obs_id = generate_obs_id(mpn, retailer_slug)
        history_entry = {
            'observation_id': obs_id,
            'observed_at': NOW,
            'manufacturer_part_number': mpn,
            'product_id': obs['product_id'],
            'product': obs['product'],
            'retailer': obs['retailer'],
            'retailer_slug': retailer_slug,
            'retailer_product_id': obs['retailer_product_id'],
            'price': obs['price'],
            'currency': obs['currency'],
            'list_price': obs.get('list_price'),
            'price_type': obs.get('price_type', 'standard'),
            'availability': obs['availability'],
            'verification_status': obs['verification_status'],
            'verification_method': obs['verification_method'],
            'verification_source': obs['verification_source'],
            'product_url': obs['product_url'],
            'evidence': obs['evidence'],
            'first_observation_for_product': obs.get('first_observation_for_product', False),
        }
        price_history['observations'].append(history_entry)
        new_observations.append(history_entry)

    # After all observations, recompute per-product aggregates
    for mpn, product in products['products'].items():
        # Recompute lowest_verified
        product['lowest_verified'] = compute_lowest_verified(product)

        # Update lowest/highest recorded from all VERIFIED retailers ever seen
        verified_prices_all = []
        for obs in price_history['observations']:
            if obs.get('manufacturer_part_number') == mpn and obs.get('verification_status') == 'VERIFIED' and obs.get('price') is not None:
                verified_prices_all.append(obs['price'])
        if verified_prices_all:
            product['lowest_recorded_price'] = min(verified_prices_all)
            product['highest_recorded_price'] = max(verified_prices_all)

        # Update current_price, current_retailer, previous_price from lowest_verified
        lv = product['lowest_verified']
        if lv['price'] is not None:
            product['previous_price'] = product.get('current_price')
            product['current_price'] = lv['price']
            product['current_retailer'] = lv['retailer_slug']
            if product['previous_price'] is not None and product['previous_price'] != lv['price']:
                change = lv['price'] - product['previous_price']
                change_pct = (change / product['previous_price'] * 100) if product['previous_price'] > 0 else 0
                product['price_change'] = round(change, 2)
                if 'price_changes' not in product:
                    product['price_changes'] = []
                product['price_changes'].append({
                    'from_price': product['previous_price'],
                    'to_price': lv['price'],
                    'change': round(change, 2),
                    'change_percent': round(change_pct, 1),
                    'detected_at': NOW,
                    'reason': f"Lowest verified price updated: {lv['retailer_slug']} at £{lv['price']}"
                })
            product['last_verified_at'] = lv['computed_at']

        product['last_checked'] = NOW

    # Update meta
    products['_updated_at'] = NOW
    price_history['_updated_at'] = NOW
    price_history['diagnostics'].append({
        'checked_at': NOW,
        'run_type': 'scheduled_daily',
        'products_checked': len(products['products']),
        'observations_added': len(new_observations),
        'price_changes_detected': len(price_changes),
        'notes': 'Daily check: P1 asus-uk-store unchanged £549.99, P2 asus-uk-store increased £499.99→£549.99 (+10.0%)',
    })

    # Save
    save_json('data/products.json', products)
    save_json('data/price-history.json', price_history)

    # Report
    print(f"=== PRICE RADAR DAILY CHECK {NOW} ===")
    print(f"Products tracked: {len(products['products'])}")
    print(f"New observations: {len(new_observations)}")
    print(f"Price/availability changes: {len(price_changes)}")
    for ch in price_changes:
        if ch['type'] in ('price_decrease', 'price_increase'):
            print(f"  {ch['mpn']} @ {ch['retailer_slug']}: £{ch['previous_price']} -> £{ch['new_price']} ({ch['change']:+.2f}, {ch['change_percent']:+.1f}%) {ch['type']}")
        else:
            print(f"  {ch['mpn']} @ {ch['retailer_slug']}: availability {ch['previous_availability']} -> {ch['new_availability']}")

    # Return summary for Telegram
    return {
        'run_time': NOW,
        'products_checked': len(products['products']),
        'observations_added': len(new_observations),
        'price_changes': price_changes,
        'status': 'completed_ok' if len(price_changes) == 0 else 'completed_with_changes',
    }


if __name__ == '__main__':
    summary = main()
    # Write summary for telegram script
    os.makedirs('C:/Users/Administrator/AppData/Local/hermes/profiles/jhermes/cache/scratch', exist_ok=True)
    with open('C:/Users/Administrator/AppData/Local/hermes/profiles/jhermes/cache/scratch/price_radar_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    print(f"\nSummary written for Telegram notification.")
