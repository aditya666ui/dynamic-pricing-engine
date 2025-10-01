from api.price_service import pricing


def test_compute_item_bands_basic():
    price_rows = {'W-001': {'base': 250.0, 'min': 200.0, 'max': 400.0}}
    payload = {
        'customer': {},
        'items': [
            {'sku': 'W-001', 'qty': 2, 'options': {'size': 'standard'}}
        ],
    }

    result = pricing.price_request(payload, price_rows)
    assert 'items' in result
    assert result['total']['target'] > 0


def test_promo_applied():
    price_rows = {'W-001': {'base': 250.0, 'min': 200.0, 'max': 400.0}}
    payload = {
        'customer': {'segment': 'VIP'},
        'items': [
            {'sku': 'W-001', 'qty': 1, 'options': {'size': 'standard'}}
        ],
        'promoCode': 'FALL-15'
    }
    result = pricing.price_request(payload, price_rows)
    # With promo and VIP, target should be < base
    assert result['items'][0]['bands']['target'] < 250.0
