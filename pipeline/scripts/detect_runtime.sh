#!/usr/bin/env bash
set -euo pipefail
src_dir="$1"
if rg -n "from fastapi import FastAPI" "$src_dir" >/dev/null; then
  echo "fastapi"
elif rg -n "from flask import Flask" "$src_dir" >/dev/null; then
  echo "flask"
else
  echo "unknown"
  exit 1
fi
