import sys
from pathlib import Path

# Ensure project root is on sys.path so imports like `api.price_service` work
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import os
from api.price_service import pricing, db
import json


def main():
    # Use local DB (postgess) via db.persist_quote
    # Build a sample pricing request matching seeded SKU
    payload = {
        'customer': {},
        'items': [{'sku': 'W-001', 'qty': 2, 'options': {'size': 'standard'}}],
    }
    # fetch price rows for SKUs
    price_rows = db.get_price_rows(['W-001'])
    result = pricing.price_request(payload, price_rows)
    quote = {
        'id': None,
        'created_by': 'seed-script',
        'payload': payload,
        'total': result['total'],
        'rationale': result.get('rationale', []),
        'status': 'draft',
    }
    qid = db.persist_quote(quote)
    print('Created quote id:', qid)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
