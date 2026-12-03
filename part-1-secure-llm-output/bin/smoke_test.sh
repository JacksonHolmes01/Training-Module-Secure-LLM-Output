#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
curl -s localhost:8000/health | grep -q '"ok":true' && echo "  ✔ service up" || { echo "  ✘ service down"; exit 1; }
bin/out.sh sql 'Acme' | grep -qi 'acme corp' && echo "  ✔ sql lookup works" || { echo "  ✘ sql failed"; exit 1; }
bin/out.sh fetch 'docs/page' | grep -qi 'public docs' && echo "  ✔ fetch works" || { echo "  ✘ fetch failed"; exit 1; }
echo "All smoke tests passed."
