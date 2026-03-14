# ShipFast API

FastAPI backend that receives project archives, runs deployment jobs, and exposes status and logs.

## Run locally

```bash
uvicorn app.main:app --reload --port 8000
```

## Required Environment Variables

- SHIPFAST_AUTH_TOKEN_SECRET
- SHIPFAST_GITHUB_CLIENT_ID
- SHIPFAST_GITHUB_CLIENT_SECRET

Optional:

- SHIPFAST_DATA_DIR (default .shipfast-data)
- SHIPFAST_DB_PATH (default .shipfast-data/shipfast.db)
