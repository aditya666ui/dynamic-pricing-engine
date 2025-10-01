import json
import logging
import uuid
import azure.functions as func
from api.price_service import db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('Processing /api/quote create request')
    try:
        payload = req.get_json()
    except ValueError:
        return func.HttpResponse('Invalid JSON', status_code=400)

    principal = auth.get_principal_from_headers(req.headers)

    quote = {
        'id': str(uuid.uuid4()),
        'payload': payload,
        'status': 'draft',
        'created_by': principal.get('userId') or principal.get('name')
    }

    quote_id = db.persist_quote(quote)
    return func.HttpResponse(json.dumps({'id': quote_id}), status_code=201, mimetype='application/json')
