import json
import logging
import azure.functions as func
from api.price_service import pricing, db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Processing /api/price request')
    try:
        payload = req.get_json()
    except ValueError:
        return func.HttpResponse('Invalid JSON', status_code=400)

    # Determine principal (roles) from headers if present (non-blocking)
    _ = auth.get_principal_from_headers(req.headers)

    # For now, use db helper to fetch price rows (local fallback is provided)
    skus = [it.get('sku') for it in payload.get('items', []) if it.get('sku')]
    price_rows = db.get_price_rows(skus)

    try:
        result = pricing.price_request(payload, price_rows)
        return func.HttpResponse(json.dumps(result), status_code=200, mimetype='application/json')
    except KeyError as exc:
        return func.HttpResponse(str(exc), status_code=404)
    except Exception:
        logging.exception('Error in pricing')
        return func.HttpResponse('Internal error', status_code=500)
