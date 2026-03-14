#!/usr/bin/env bash
set -euo pipefail
framework="$1"
if [ "$framework" = "fastapi" ]; then
  uvicorn main:app --host 0.0.0.0 --port 8080
elif [ "$framework" = "flask" ]; then
  gunicorn app:app --bind 0.0.0.0:8080
else
  echo "Unsupported framework: $framework"
  exit 1
fi
