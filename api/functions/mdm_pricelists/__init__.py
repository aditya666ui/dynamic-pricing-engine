import json
import logging
import azure.functions as func
from api.price_service import db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('MDM pricelists request')
    principal = auth.get_principal_from_headers(req.headers)
    if not auth.has_role(principal, 'MDM.Admin'):
        return func.HttpResponse('Forbidden', status_code=403)

    method = req.method
    if method == 'GET':
        parts = req.route_params
        market = parts.get('market')
        channel = parts.get('channel')
        currency = parts.get('currency')
        sku = parts.get('sku')
        pl = db.get_pricelist(market, channel, currency, sku)
        if not pl:
            return func.HttpResponse('Not found', status_code=404)
        return func.HttpResponse(json.dumps(pl), status_code=200, mimetype='application/json')

    if method == 'PUT':
        try:
            payload = req.get_json()
        except ValueError:
            return func.HttpResponse('Invalid JSON', status_code=400)
        market = req.route_params.get('market')
        channel = req.route_params.get('channel')
        currency = req.route_params.get('currency')
        sku = req.route_params.get('sku')
        key = db.upsert_pricelist(market, channel, currency, sku, payload)
        db.write_audit('pricelist', key, 'upsert', principal.get('userId'), payload)
        return func.HttpResponse(json.dumps({'key': key}), status_code=200, mimetype='application/json')

    return func.HttpResponse('Method not allowed', status_code=405)
