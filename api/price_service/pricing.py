"""Simple rules-based pricing engine for the prototype.

This module implements a small, deterministic pricing function that can be
called by an HTTP handler. It is intentionally simple and well commented to
help a beginner understand the steps.
"""
from typing import Dict, List, Any
import time


def compute_item_bands(
    base: float,
    base_min: float,
    base_max: float,
    qty: int,
    multipliers: List[Dict[str, Any]],
    option_adjust: float = 1.0,
) -> Dict[str, Any]:
    """Compute min/target/max bands for a single item.

    Args:
        base: base price from price_list
        base_min: allowed minimum from price_list
        base_max: allowed maximum from price_list
        qty: item quantity
        multipliers: list of multipliers (each is dict with 'name' and 'mult')
        option_adjust: multiplicative adjustment for options (e.g., size)

    Returns:
        dict with bands and applied rationale
    """
    start = time.time()
    rationale: List[str] = []
    # Apply multipliers multiplicatively to the base to get the target
    total_mult = 1.0
    for m in multipliers:
        name = m.get('name')
        mult = float(m.get('mult', 1.0))
        total_mult *= mult
        rationale.append(f"{name}: x{mult}")

    # Apply option-level adjustment
    if option_adjust != 1.0:
        total_mult *= option_adjust
        rationale.append(f"Options adjustment: x{option_adjust}")

    target = round(base * total_mult, 2)

    # Compute min/max bands with guards using the base_min/base_max
    # Ensure min does not go below base_min, and max does not exceed base_max
    computed_min = round(min(target * 0.95, base_max), 2)
    computed_max = round(max(target * 1.15, base_min), 2)

    # Ensure we respect configured floor/ceiling
    band_min = max(round(base_min, 2), round(computed_min, 2))
    band_max = min(round(base_max, 2), round(computed_max, 2))

    latency_ms = int((time.time() - start) * 1000)

    return {
        "bands": {
            "min": band_min * qty,
            "target": target * qty,
            "max": band_max * qty,
        },
        "rationale": rationale,
        "latencyMs": latency_ms,
    }


def price_request(payload: Dict[str, Any], price_rows: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """Compute prices for a pricing request.

    Args:
        payload: incoming request with context, customer, items
        price_rows: lookup table mapping sku -> {base, min, max}

    Returns: response-like dict with items and totals
    """
    start = time.time()
    items = payload.get('items', [])
    response_items = []
    total_min = total_target = total_max = 0.0
    overall_rationale: List[str] = []

    for it in items:
        sku = it.get('sku')
        qty = int(it.get('qty', 1))
        options = it.get('options', {})

        if sku not in price_rows:
            raise KeyError(f"SKU not found: {sku}")

        row = price_rows[sku]
        base = float(row.get('base'))
        base_min = float(row.get('min'))
        base_max = float(row.get('max'))

        # Build multipliers from context (very small example rules)
        multipliers = []

        # Customer segment multiplier (VIP gets small discount)
        seg = payload.get('customer', {}).get('segment')
        if seg == 'VIP':
            multipliers.append({'name': 'Segment:VIP', 'mult': 0.97})

        # Promo code
        promo = payload.get('promoCode')
        if promo == 'FALL-15':
            multipliers.append({'name': 'Promo:FALL-15', 'mult': 0.85})

        # Inventory tight example (if inventory is provided in item)
        if it.get('inventory') == 'tight':
            multipliers.append({'name': 'Inventory:Tight', 'mult': 1.04})

        # Option adjust example: large sizes cost more
        option_adjust = 1.0
        if options.get('size') == 'large':
            option_adjust = 1.2

        item_result = compute_item_bands(base, base_min, base_max, qty, multipliers, option_adjust)

        response_items.append({
            'sku': sku,
            'qty': qty,
            'bands': item_result['bands'],
            'rationale': item_result['rationale'],
        })

        total_min += item_result['bands']['min']
        total_target += item_result['bands']['target']
        total_max += item_result['bands']['max']

        overall_rationale.extend(item_result['rationale'])

    total_latency = int((time.time() - start) * 1000)

    return {
        'items': response_items,
        'total': {'min': round(total_min, 2), 'target': round(total_target, 2), 'max': round(total_max, 2)},
        'rationale': overall_rationale,
        'latencyMs': total_latency,
    }
