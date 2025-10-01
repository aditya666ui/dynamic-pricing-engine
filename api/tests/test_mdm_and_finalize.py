from api.price_service import db


def test_upsert_and_get_product(tmp_path):
    # isolate data dir
    db._save_local_quotes({})
    prod = {'title': 'Test Product', 'status': 'draft'}
    pid = db.upsert_product(prod)
    fetched = db.get_product(pid)
    assert fetched['title'] == 'Test Product'


def test_search_products(tmp_path):
    prod = {'title': 'Searchable Product', 'status': 'published'}
    pid = db.upsert_product(prod)
    results = db.search_products('Searchable', 'published')
    assert any(r['id'] == pid for r in results)


def test_quote_finalize_below_min_requires_override(tmp_path):
    # Create a sample quote with total.min
    quote = {
        'id': 'q-1',
        'payload': {'total': {'min': 100.0, 'target': 120.0, 'max': 140.0}},
        'status': 'draft'
    }
    db._save_local_quotes({'q-1': quote})
    # Simulate finalize where finalPrice is below min and no override
    from api.functions.quote_finalize import main as finalize_main

    class DummyReq:
        def __init__(self, body):
            self._body = body
            self.headers = {}

        def get_json(self):
            return self._body

    req = DummyReq({'quoteId': 'q-1', 'finalPrice': 90.0})
    res = finalize_main(req)
    assert res.status_code == 403
