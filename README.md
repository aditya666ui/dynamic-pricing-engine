# Dynamic Pricing Engine — Prototype (Cloud-first)

This repository contains a prototype implementation for the "Dynamic Pricing Engine for Home Improvement Sales Reps" assignment.

Overview
- Frontend: Azure Static Web Apps (React) — not implemented in detail yet.
- Backend: Azure Functions (Python) — pricing, quotes, mdm endpoints.
- Data: Supabase Postgres (schema + seed SQL provided).

This initial scaffold focuses on the backend pricing engine and APIs so you can run and test locally and deploy to Azure later.

```markdown
# Dynamic Pricing Engine — Prototype (Cloud-first)

This repository contains a prototype implementation for the "Dynamic Pricing Engine for Home Improvement Sales Reps" assignment.

Overview
- Frontend: Azure Static Web Apps (React) — minimal demo in `apps/web`.
- Backend: Azure Functions (Python) — pricing, quotes, MDM endpoints (local FastAPI wrapper for convenience).
- Data: Supabase Postgres (schema + seed SQL provided). Local JSON fallbacks are used for development.

This scaffold focuses on a cloud-first design but stays runnable locally using JSON fallback files in `api/data/`.

## Quick start (beginner-friendly)

Follow these steps to run the project locally on Windows (PowerShell). Run commands from the repository root (`d:\HeadtoNet\Dynamic Pricing Engine`).

1) Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation due to execution policy, either run PowerShell as Administrator and set:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

or skip activation and call the venv python directly (examples below show the activated form).

2) Install Python dependencies

```powershell
.\.venv\Scripts\python -m pip install -r api/requirements.txt
```

3) Run tests (quick validation)

```powershell
.\.venv\Scripts\python -m pytest -q
```

Expected: `7 passed` when running with the default JSON fallback.

4) Run the backend API locally (FastAPI wrapper for convenience)

```powershell
.\.venv\Scripts\python -m uvicorn api.price_service.main:app --reload --port 8000
```

Open `http://localhost:8000/docs` to see the interactive OpenAPI docs (example requests) or call `POST /api/price` to test pricing.

5) Frontend (minimal React demo)

The frontend is a simple Vite/React demo in `apps/web`. To run it you need Node.js and npm installed. From `apps/web`:

```powershell
cd apps/web
npm install
npm run dev
```

Alternatively, build and serve the static folder for a quick preview.

The demo `App.jsx` now includes a "Get Price" button that will POST the sample request in `api/data/examples/price_request_example.json` to the local API and display the response.

6) Optional: Use Postgres / Supabase (production path)

By default the project uses JSON fallbacks in `api/data/*.json`. To switch to Postgres (Supabase): set these environment variables (in PowerShell or `api/local.settings.json`):

- `PGHOST`
- `PGPORT`
- `PGUSER`
- `PGPASSWORD`
- `PGDATABASE`

Then run the seed script if you want sample data:

```powershell
.\.venv\Scripts\python scripts\seed_supabase.py
```

7) Quick file map (where to look)

- `api/price_service/pricing.py` — core pricing engine (pure Python, unit-testable). Modify pricing rules here.
- `api/price_service/db.py` — DB abstraction with Postgres pool + JSON fallback. Key helpers: `get_price_rows`, `persist_quote`, MDM helpers.
- `api/price_service/auth.py` — principal parsing and role checks (SWA header / `MOCK_USER` env for local dev).
- `api/price_service/main.py` — FastAPI wrapper used for local dev/testing.
- `api/functions/` — Azure Functions stubs (HttpTrigger handlers) for cloud deployment.
- `apps/web/` — minimal React app and static assets.
- `sql/` — `schema.sql` and `seed.sql` for Postgres/Supabase.
- `scripts/seed_supabase.py` — convenience script to seed Postgres (uses env vars above).

## Common tasks (cheat-sheet)

Activate venv and install deps (single-line):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; .\.venv\Scripts\python -m pip install -r api/requirements.txt
```

Run tests:

```powershell
.\.venv\Scripts\python -m pytest -q
```

Start local API server:

```powershell
.\.venv\Scripts\python -m uvicorn api.price_service.main:app --reload --port 8000
```

Seed Postgres (if configured):

```powershell
.\.venv\Scripts\python scripts\seed_supabase.py
```

## Notes, security, and next steps

- Auth is prototype-level: JWT verification via JWKS is not fully implemented. For production, integrate Azure AD B2C or Supabase auth and verify tokens server-side.
- The code uses safe JSON fallbacks so you can experiment locally before provisioning cloud resources.

Next steps I can do for you (pick one):
- Finish polishing the README with example payloads and screenshots.
- Run linters/type-check and fix minor issues.
- Add frontend examples that call the live local API and demonstrate flows (quote create/finalize).

Tell me which one you'd like next and I'll proceed.

``` 

## Examples (sample payloads)

You can find sample request/response JSON files in `api/data/examples/`:

- `price_request_example.json` — example `POST /api/price` input.
- `price_response_example.json` — sample response showing unit prices, totals, and reasons.

To test manually with `curl` or Postman, start the local API (see Quick start) and POST the `price_request_example.json` body to `http://localhost:8000/api/price`.

Example (PowerShell + curl):

```powershell
curl -H "Content-Type: application/json" -d (Get-Content -Raw api/data/examples/price_request_example.json) http://localhost:8000/api/price
```

## Requirements -> Implementation mapping

This section maps assignment requirements to what's implemented in this repository. Use this as a checklist when preparing deliverables.

- Functional: Compute recommended price ranges per product/variant and produce a quote (min/target/max) — Implemented in `api/price_service/pricing.py` with `price_request` and `compute_item_bands` functions. Unit tests in `tests/test_pricing.py` cover happy path and edge cases.
- Functional: Persist quotes and support quote finalize flow with manager override rules — Implemented in `api/price_service/db.py` (`persist_quote`) and functions `api/functions/quote_finalize` which enforce below-min overrides and record audit.
- Functional: MDM endpoints to upsert products and pricelists — Implemented as Azure Functions stubs in `api/functions/mdm_*` and DB helpers in `api/price_service/db.py` with JSON fallbacks.
- Non-functional: Local-first dev with JSON fallback and tests — Implemented across `api/data/*.json` and tests. Switch to Postgres/Supabase by setting PG* env vars and running `scripts/seed_supabase.py`.
- Non-functional: Clear API surface and docs — Local FastAPI wrapper (`api/price_service/main.py`) exposes an OpenAPI UI at `/docs` for manual testing.

If you want, I can generate a short slide or report summarizing these mappings for submission.


## Deployment & GitHub Actions (secrets and checklist)

This repository includes a GitHub Actions workflow at `.github/workflows/ci-deploy.yml` which runs tests and contains a stubbed deployment step for Azure Static Web Apps. Before enabling automatic deployment, add the following GitHub Secrets to your repository (Settings -> Secrets -> Actions):

- `PGHOST` - Postgres host (e.g. `db.xxx.supabase.co`)
- `PGPORT` - Postgres port (usually `5432`)
- `PGUSER` - Postgres user (e.g. `postgres`)
- `PGPASSWORD` - Postgres password
- `PGDATABASE` - Postgres database name (e.g. `postgres`)
- `AZURE_STATIC_WEB_APPS_API_TOKEN` - token for Azure Static Web Apps deployment (if you will deploy)
- `JWKS_URL` - (optional) JWKS JSON endpoint for production JWT verification

Checklist to enable CI/CD:

1. Add the secrets above to the GitHub repository.
2. Update `.github/workflows/ci-deploy.yml` if your app or api directories differ from `apps/web` and `api`.
3. If deploying to Azure Static Web Apps, create the Static Web App in Azure, then store the deployment token in `AZURE_STATIC_WEB_APPS_API_TOKEN`.
4. Merge to `main` to trigger the deploy job (it runs only on `main`/`master`).

Security note: Do not commit secret values into the repository. Use environment secrets in GitHub or Azure App Settings.
