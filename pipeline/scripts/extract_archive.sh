#!/usr/bin/env bash
set -euo pipefail
archive_path="$1"
target_dir="$2"
mkdir -p "$target_dir"
tar -xzf "$archive_path" -C "$target_dir"
