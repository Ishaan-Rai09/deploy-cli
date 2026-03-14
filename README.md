# ShipFast

ShipFast is a CLI-first deployment system for Python web apps.

## Components

- `shipfast-cli`: End-user command line tool
- `shipfast-api`: Backend API for auth, deployments, logs, status
- `pipeline`: Build/deploy templates and scripts
- `docs` and `web`: Documentation content and landing site

## Quick Start

1. Configure environment variables from `.env.example`.
2. Run API:
   - `cd shipfast-api`
   - `pip install -e .`
   - `uvicorn app.main:app --reload --port 8000`
3. Run CLI:
   - `cd ../shipfast-cli`
   - `pip install -e .`
   - `set SHIPFAST_API_URL=http://localhost:8000`
   - `shipfast login`
   - `shipfast deploy`
