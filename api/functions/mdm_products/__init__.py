import json
import logging
import azure.functions as func
from api.price_service import db, auth


def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info('MDM products request')
    principal = auth.get_principal_from_headers(req.headers)
    if not auth.has_role(principal, 'MDM.Admin'):
        return func.HttpResponse('Forbidden', status_code=403)

    method = req.method
    if method == 'GET':
        pid = req.route_params.get('id') if hasattr(req, 'route_params') else None
        if pid:
            prod = db.get_product(pid)
            if not prod:
                return func.HttpResponse('Not found', status_code=404)
            return func.HttpResponse(json.dumps(prod), status_code=200, mimetype='application/json')
        else:
            search = req.params.get('search') if req.params else None
            status = req.params.get('status') if req.params else None
            prods = db.search_products(search, status)
            return func.HttpResponse(json.dumps(prods), status_code=200, mimetype='application/json')

    if method == 'POST':
        try:
            payload = req.get_json()
        except ValueError:
            return func.HttpResponse('Invalid JSON', status_code=400)
        pid = db.upsert_product(payload)
        db.write_audit('product', pid, 'create_or_update', principal.get('userId'), payload)
        return func.HttpResponse(json.dumps({'id': pid}), status_code=201, mimetype='application/json')

    if method == 'PATCH':
        try:
            payload = req.get_json()
        except ValueError:
            return func.HttpResponse('Invalid JSON', status_code=400)
        pid = payload.get('id')
        if not pid:
            return func.HttpResponse('id required', status_code=400)
        db.upsert_product(payload)
        db.write_audit('product', pid, 'patch', principal.get('userId'), payload)
        return func.HttpResponse(json.dumps({'id': pid}), status_code=200, mimetype='application/json')

    return func.HttpResponse('Method not allowed', status_code=405)
