#!/bin/bash
# Launch Hirameki with French interface
# This script explicitly sets the language to French

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

export HIRAMEKI_LANG=fr

exec "$SCRIPT_DIR/.venv/bin/python3" "$SCRIPT_DIR/hirameki.py" "$@"
