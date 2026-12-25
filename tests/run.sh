#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT"

echo "========================================"
echo "FABRIC EMBEDDED ANALYTICS - TEST SUITE"
echo "========================================"

echo ""
echo "========== COMPILE SERVICE LAYER =========="

rm -rf tests/.compiled

./frontend/node_modules/.bin/tsc \
  --project tests/tsconfig.json

printf '{"type":"commonjs"}\n' \
  > tests/.compiled/package.json

echo ""
echo "========== AUTOMATED SERVICE TESTS =========="

node --test tests/*.test.cjs

echo ""
echo "========== PYTHON VALIDATION =========="

for file in tests/*.test.py; do
  if [ -f "$file" ]; then
    python3 "$file"
  fi
done

echo ""
echo "========== TYPESCRIPT VALIDATION =========="

npm --prefix frontend run typecheck

echo ""
echo "========== PRODUCTION BUILD =========="

npm --prefix frontend run build

echo ""
echo "========================================"
echo "ALL CONFIGURED VALIDATIONS PASSED"
echo "========================================"
