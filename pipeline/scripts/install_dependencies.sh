#!/usr/bin/env bash
set -euo pipefail
src_dir="$1"
if [ -f "$src_dir/requirements.txt" ]; then
  pip install -r "$src_dir/requirements.txt"
elif [ -f "$src_dir/pyproject.toml" ]; then
  pip install "$src_dir"
else
  echo "No supported dependency file found"
  exit 1
fi
