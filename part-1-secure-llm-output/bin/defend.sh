#!/usr/bin/env bash
# Turn the output defenses on or off, then restart the API.
#   bin/defend.sh status | <name> on|off | all on|off | level <0-5>
# Names: encode links sql shell fetch
set -euo pipefail
cd "$(dirname "$0")/.."
[[ -f .env ]] || cp .env.example .env
ORDER=(ENCODE LINKS SQL SHELL FETCH)
setv(){ if grep -qE "^OUT_$1=" .env; then sed -i.bak "s/^OUT_$1=.*/OUT_$1=$2/" .env && rm -f .env.bak; else echo "OUT_$1=$2">>.env; fi; }
restart(){ docker compose up -d api >/dev/null 2>&1; for i in $(seq 1 30); do curl -s localhost:8000/health|grep -q '"ok":true'&&{ echo "Service ready.";return;};sleep 2;done;echo "not up";exit 1; }
case "${1:-}" in
  status) grep -E '^OUT_' .env|sed 's/^/  /';exit 0;;
  level) n="${2:?0-5}"; for i in "${!ORDER[@]}"; do [[ $i -lt $n ]]&&setv "${ORDER[$i]}" true||setv "${ORDER[$i]}" false;done; restart;;
  all) v=$([[ "${2:-}" == on ]]&&echo true||echo false); for d in "${ORDER[@]}";do setv "$d" "$v";done; restart;;
  encode|links|sql|shell|fetch) v=$([[ "${2:-}" == on ]]&&echo true||echo false); setv "$(echo "$1"|tr a-z A-Z)" "$v"; restart;;
  *) echo "usage: bin/defend.sh status|<name> on|off|all on|off|level N";exit 1;;
esac
