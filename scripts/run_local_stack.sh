#!/usr/bin/env bash
set -euo pipefail
export SHIPFAST_API_URL=http://localhost:8000
uvicorn app.main:app --app-dir shipfast-api --reload --port 8000
