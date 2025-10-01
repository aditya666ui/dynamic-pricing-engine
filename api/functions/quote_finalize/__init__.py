import json
import logging
import os
import azure.functions as func
from api.price_service import db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Processing /api/quote/finalize request')
    try:
        payload = req.get_json()
    except ValueError:
        return func.HttpResponse('Invalid JSON', status_code=400)

    quote_id = payload.get('quoteId')
    if not quote_id:
        return func.HttpResponse('quoteId required', status_code=400)

    # Load existing quotes and update status using db persistence helper
    quotes = db._load_local_quotes()
    if quote_id not in quotes:
        return func.HttpResponse('Quote not found', status_code=404)

    quote = quotes[quote_id]
    final_price = payload.get('finalPrice')
    override_token = payload.get('overrideToken')

    # For each item, ensure final price >= min unless override by manager
    # Simple check: compare total.min from quote payload if present
    total_min = 0
    if 'total' in quote.get('payload', {}):
        total_min = quote['payload']['total'].get('min', 0)

    if final_price is not None and final_price < total_min:
        # Allow manager role to finalize below-min without token
        principal = auth.get_principal_from_headers(req.headers)
        if not auth.has_role(principal, 'Manager'):
            # otherwise require override token (placeholder validation)
            if not override_token or override_token != os.getenv('MANAGER_OVERRIDE_TOKEN', 'MANAGER_OVERRIDE_TOKEN'):
                return func.HttpResponse(
                    'Below minimum price - manager override required', status_code=403
                )

    quote['status'] = 'finalized'
    quote['final_price'] = final_price
    db._save_local_quotes(quotes)

    return func.HttpResponse(
        json.dumps({'id': quote_id, 'status': 'finalized'}),
        status_code=200,
        mimetype='application/json',
    )
