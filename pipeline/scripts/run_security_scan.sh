#!/usr/bin/env bash
set -euo pipefail
src_dir="$1"
if command -v pip-audit >/dev/null; then
  pip-audit || true
else
  echo "pip-audit not installed, skipping"
fi
