#!/usr/bin/env bash
# Send a model output to a sink and see what the app does with it.
#   bin/out.sh <html|markdown|sql|shell|fetch> '<model output>'
#   bin/out.sh note '<model output>'     # store it, then view /notes/<id> as HTML
set -euo pipefail
sink="${1:?sink}"; output="${2:-}"
body=$(SINK="$sink" OUT="$output" python3 -c 'import json,os;print(json.dumps({"sink":os.environ["SINK"],"output":os.environ["OUT"]}))')
if [[ "$sink" == "note" ]]; then
  nbody=$(OUT="$output" python3 -c 'import json,os;print(json.dumps({"output":os.environ["OUT"]}))')
  curl -s -H "Content-Type: application/json" -d "$nbody" localhost:8000/notes | python3 -m json.tool
else
  curl -s -H "Content-Type: application/json" -d "$body" localhost:8000/act | python3 -m json.tool
fi
