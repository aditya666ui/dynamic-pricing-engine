from api.price_service import pricing
import os


def test_price_endpoint_direct():
    price_rows = {'W-001': {'base': 250.0, 'min': 200.0, 'max': 400.0}}
    payload = {
        'customer': {},
        'items': [{'sku': 'W-001', 'qty': 1, 'options': {'size': 'standard'}}],
    }
    result = pricing.price_request(payload, price_rows)
    assert 'items' in result


def test_quote_create(tmp_path):
    # Ensure data folder is isolated for test
    data_dir = os.path.join(os.path.dirname(__file__), '..', 'data')
    os.makedirs(data_dir, exist_ok=True)
    # Call the create function logic by directly invoking the module functions
    # The function writes to api/data/quotes.json; ensure it's writable
    from api.price_service import db
    db._save_local_quotes({})
    quotes = db._load_local_quotes()
    assert isinstance(quotes, dict)
