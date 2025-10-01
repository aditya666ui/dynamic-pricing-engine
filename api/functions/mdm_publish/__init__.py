import json
import logging
import azure.functions as func
from api.price_service import db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('MDM publish request')
    principal = auth.get_principal_from_headers(req.headers)
    if not auth.has_role(principal, 'MDM.Admin'):
        return func.HttpResponse('Forbidden', status_code=403)

    parts = req.route_params
    product_id = parts.get('productId')
    if not product_id:
        return func.HttpResponse('productId required', status_code=400)

    prod = db.get_product(product_id)
    if not prod:
        return func.HttpResponse('Not found', status_code=404)

    prod['status'] = 'published'
    db.upsert_product(prod)
    db.write_audit(
        'product', product_id, 'publish', principal.get('userId'), {'status': 'published'}
    )

    return func.HttpResponse(
        json.dumps({'id': product_id, 'status': 'published'}),
        status_code=200,
        mimetype='application/json',
    )
