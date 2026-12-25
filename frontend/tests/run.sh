#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
trap 'rm -rf .test-build' EXIT
./node_modules/.bin/tsc --target ES2022 --module commonjs --strict --skipLibCheck --outDir .test-build src/services/{security,environment,operations,analytics}.ts
printf '{"type":"commonjs"}\n' > .test-build/package.json
node --test tests/services.test.cjs
