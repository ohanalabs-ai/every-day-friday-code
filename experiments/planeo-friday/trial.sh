#!/usr/bin/env bash
# macOS / Linux. No system installs, no global npm packages, no writes to ~/.friday.
set -euo pipefail
umask 077
mode="${1:---view}"
case "$mode" in
  --view|--check) [ "$#" -le 1 ] || exit 2 ;;
  --prepare|--live) [ "$#" -eq 2 ] && [[ "$2" = /* ]] || { echo "Pass an absolute path to a separate profile." >&2; exit 2; } ;;
  *) echo 'Usage: bash trial.sh [--view | --check | --prepare /new/profile | --live /existing/profile]' >&2; exit 2 ;;
esac
kit="$(cd "$(dirname "$0")" && pwd)"
sha=3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218
src="${FRIDAY_SOURCE:-$HOME/.cache/planeo-trials/friday-$sha}"
node -e 'if(Number(process.versions.node.split(".")[0])<22) throw Error("Please install Node 22 or 24 first")'
if [[ ! -e "$src" && -z "${FRIDAY_SOURCE:-}" ]]; then
  mkdir -p "$(dirname "$src")"
  git -c advice.detachedHead=false clone --quiet --depth 1 --branch v0.4.24 https://github.com/splashxmoon/friday-code.git "$src"
fi
cd "$src"
[[ "$(git rev-parse HEAD)" = "$sha" ]] && git diff --quiet HEAD -- || { echo 'Expected an unmodified Friday v0.4.24 checkout.' >&2; exit 1; }
if [[ ! -d node_modules/tsx || ! -f node_modules/.package-lock.json ]]; then
  npm ci --ignore-scripts --omit=dev --no-audit --no-fund
fi
if [[ "$mode" = --live ]]; then
  [[ -f "$2/planeo-friday-version" && "$(cat "$2/planeo-friday-version")" = "$sha" && -f "$2/friday-data/data.json" ]] || { echo 'Use --prepare with a new directory first.' >&2; exit 1; }
  echo 'Starting standard Friday with your local environment, sign-ins and tools. Keep the entry link private.'
  unset FRIDAY_JOIN FRIDAY_SERVICE FRIDAY_HOST FRIDAY_TEAMMATES_DRY FRIDAY_MESH_FILE FRIDAY_CLI
  export FRIDAY_HOME="$2/friday-data" FRIDAY_NO_TELEMETRY=1 FRIDAY_NO_TOOL_UPDATES=1 FRIDAY_RELAY=off FRIDAY_BUILTIN_TAILNET=0
  exec node bin/friday.mjs --no-open
fi
dest=''
if [[ "$mode" = --prepare ]]; then dest="$2"; fi
# Separate HOME + reduced environment before loading Friday. The harness dry-run flag
# applies to the crew only. The interactive UI is a real app, not a security sandbox.
scratch="$(mktemp -d)"
env -i PATH="$PATH" HOME="$scratch" FRIDAY_NO_TELEMETRY=1 FRIDAY_TEAMMATES_DRY=1 PLANEO_PREPARE="$dest" node --import tsx "$kit/trial.mjs" "$mode"
