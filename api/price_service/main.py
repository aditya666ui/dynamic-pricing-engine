"""FastAPI wrapper for the pricing engine to run and test locally.

This is a convenience local server. For Azure Functions, we will later
convert endpoints to HttpTriggers with the same contracts.
"""
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel
from typing import Any, Dict
from api.price_service import pricing

app = FastAPI()


class PriceItem(BaseModel):
    sku: str
    qty: int = 1
    options: Dict[str, Any] = {}


class PriceRequest(BaseModel):
    context: Dict[str, Any] = {}
    customer: Dict[str, Any] = {}
    items: list[PriceItem]
    promoCode: str | None = None


# Example in-memory price_rows for local testing
PRICE_ROWS = {
    'W-001': {'base': 250.0, 'min': 200.0, 'max': 400.0},
    'D-001': {'base': 150.0, 'min': 120.0, 'max': 300.0},
}


@app.post('/api/price')
async def api_price(req: PriceRequest, request: Request):
    try:
        payload = req.dict()
        result = pricing.price_request(payload, PRICE_ROWS)
        return result
    except KeyError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
