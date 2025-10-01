This repository includes a GitHub Actions workflow `.github/workflows/ci-deploy.yml` that runs tests and can deploy the frontend and API to Azure Static Web Apps.

Follow these steps to enable CI/CD deployment:

1. Create an Azure Static Web App resource (portal.azure.com) and select "API" as "Azure Functions" using the Python runtime.
2. In the Static Web App's Deployment Center, create or retrieve a deployment token and add it to your GitHub repository secrets as `AZURE_STATIC_WEB_APPS_API_TOKEN`.
3. Add the following GitHub Secrets (Repository -> Settings -> Secrets -> Actions):
   - `AZURE_STATIC_WEB_APPS_API_TOKEN` - deployment token for the Static Web App
   - `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`, `PGDATABASE` - if you want the app or CI to use your Supabase Postgres
   - `JWKS_URL` - (optional) JWKS endpoint for JWT verification
   - `JWT_AUDIENCE`, `JWT_ISSUER` - (optional) expected audience / issuer
   - `MANAGER_OVERRIDE_TOKEN` - (optional) custom override token for finalize flow
4. Ensure your frontend builds correctly locally: from `apps/web` run `npm ci` and `npm run build`. The workflow will run the same commands.
5. If your app's static output folder differs from `apps/web/dist`, update `output_location` in `.github/workflows/ci-deploy.yml`.
6. Push to the `main` branch to trigger the deploy job.

Notes:
- The workflow builds the frontend (Node) and runs Python tests. It then calls the Azure Static Web Apps deploy action which expects the `apps/web` build output and the `api` folder to contain Azure Functions handlers.
- Do not store secret values in the repository. Use GitHub Secrets.

If you'd like, I can open a PR with these CI changes and provide exact Azure resource creation commands (Azure CLI) you can run locally. Let me know if you want that.
