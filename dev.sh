#!/usr/bin/env bash
set -euo pipefail

# Load .env so PORT and other vars are available in this shell
if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

PORT=${PORT:-3008}

echo "  Flask dev server starting on http://localhost:${PORT}"
echo ""

uv run flask run --debug --host=0.0.0.0 --port="${PORT}"
