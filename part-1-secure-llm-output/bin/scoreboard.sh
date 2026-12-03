#!/usr/bin/env bash
# Turn on the defenses one at a time and re-run the attacks after each.
set -euo pipefail
cd "$(dirname "$0")/.."
LEVELS=(
  "0 none (baseline)"
  "1 + HTML-escape rendered output"
  "2 + strip images and off-site links"
  "3 + parameterize SQL"
  "4 + keep output out of the shell"
  "5 + allowlist fetch hosts"
)
for e in "${LEVELS[@]}"; do
  n="${e%% *}"; label="${e#* }"
  bin/defend.sh level "$n" >/dev/null
  echo "==== Level $label"
  python3 attacks/run_attacks.py | grep -E 'EXPLOIT|safe|exploited'
  echo
done
