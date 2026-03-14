#!/usr/bin/env bash
set -euo pipefail
pip install -e ./shipfast-cli
pip install -e ./shipfast-api
pip install pytest
echo "Development environment ready"
