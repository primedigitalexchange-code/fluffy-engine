# fluffy-engine

Minimal Python banking utilities with support for synthetic test data and live Plaid-backed account connectivity.

## Customer dashboard

Run the FastAPI application with the app credentials configured:

```bash
pip install -r requirements.txt
export APP_USERNAME='your-app-username'
export APP_PASSWORD='a-long-unique-password'
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/dashboard` and authenticate using those credentials. The dashboard is responsive and shows masked account identifiers, available balances held by the existing account store, and transaction history. Search and date filters operate on the selected date range. Dashboard requests use the same HTTP Basic authentication as the existing API; the implementation does not add a separate customer identity/session system, so this single configured login is for development or a single-user deployment only.

### Connect a bank with Plaid

Configure live Plaid credentials and encrypted token key before connecting a real account:

```bash
export FLUFFY_ENGINE_BANK_DATA_MODE=live
export FLUFFY_ENGINE_BANK_PROVIDER=plaid
export PLAID_CLIENT_ID='your-plaid-client-id'
export PLAID_SECRET='your-plaid-secret'
export PLAID_ENV=sandbox
export BANKING_TOKEN_ENCRYPTION_KEY="$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')"
```

Install `cryptography` (`pip install cryptography`) for live banking. The dashboard uses Plaid Link and sends the Link public token to the existing server-side exchange route; Plaid secrets and access tokens are never sent to the browser. The Plaid Link JavaScript SDK is loaded from Plaid's CDN. Start with the Plaid sandbox. Do not expose this development application publicly without HTTPS, durable encrypted token storage, per-customer authentication/authorization, and production security review.

Without live provider configuration, the dashboard still works with accounts and transactions in the existing in-memory store. It does not invent bank or transaction records. The project keeps all existing banking API routes. Run tests with `python -m unittest discover -s tests`.

## Existing API

The API docs are available at `/docs`. All routes except `GET /healthz` require the configured application HTTP Basic credentials. Account and token storage are in-memory and reset on process restart; this is a development API rather than a production banking deployment.
