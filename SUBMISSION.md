Dynamic Pricing Engine — Submission Report

This file maps the assignment requirements to implemented code and shows quick verification steps.

Requirements mapping

- Compute recommended price ranges per product/variant and produce a quote (min/target/max)
  - Implemented in `api/price_service/pricing.py` (functions `compute_item_bands`, `price_request`).

- Persist quotes and support finalize flow with manager override rules
  - Implemented in `api/price_service/db.py` (`persist_quote`) and `api/functions/quote_finalize/__init__.py` for finalize logic. Local JSON fallback in `api/data/quotes.json`.

- MDM endpoints to create/update products and pricelists
  - Implemented as Azure Functions stubs under `api/functions/mdm_*` and DB helpers in `api/price_service/db.py`.

- Local development with JSON fallbacks
  - `api/data/*.json` contains local sample data and the `db.py` module will use Postgres only when PG* env vars are set.

Verification

- Unit tests:
  - Run `.venv\Scripts\python -m pytest -q` → Expected: `7 passed`.

- Manual pricing call (local API):
  - Start server: `.venv\Scripts\python -m uvicorn api.price_service.main:app --reload --port 8000`
  - POST `api/data/examples/price_request_example.json` to `http://localhost:8000/api/price` (see README for curl example)

Notes and caveats

- JWT verification is prototype-level. Replace `auth.parse_jwt_token` with proper JWKS-based verification before production.
- CI is added in `.github/workflows/ci.yml` to run tests, flake8 and mypy.


