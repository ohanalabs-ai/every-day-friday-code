#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
action="${1:-help}"
if [[ $# -gt 0 ]]; then shift; fi
node -e 'if(Number(process.versions.node.split(".")[0])<22) throw Error("Node 22+ required")'
export FRIDAY_NO_TELEMETRY=1 FRIDAY_NO_TOOL_UPDATES=1 FRIDAY_NO_PTY_INSTALL=1 FRIDAY_RELAY=off FRIDAY_BUILTIN_TAILNET=0
unset FRIDAY_JOIN FRIDAY_SERVICE FRIDAY_HOST FRIDAY_TEAMMATES_DRY FRIDAY_MESH_FILE FRIDAY_CLI PLANEO_PREPARE FRIDAY_PTY_BASE
if [[ "$(uname -s)" = Darwin ]]; then
  base="$HOME/.cache/planeo-trials/friday-mac-pty-1.1.0"
  export FRIDAY_PTY_BASE="$base/package.json"
fi
if [[ "$action" = install ]]; then
  npm ci --ignore-scripts --no-audit --no-fund
  if [[ -n "${base:-}" ]]; then
    mkdir -p "$base"
    [[ ! -L "$base" ]] || exit 1
    cp planeo/mac-pty/package*.json "$base/"
    (cd "$base"; npm ci --ignore-scripts --no-audit --no-fund)
    cpu="$(node -p process.arch)"
    chmod 700 "$base/node_modules/@homebridge/node-pty-prebuilt-multiarch/prebuilds/darwin-$cpu/spawn-helper"
  fi
  exec node --import tsx planeo/checks/check-pty.mjs
fi
[[ -d node_modules/tsx ]] || { echo 'Run bash planeo/run.sh install first.' >&2; exit 1; }
safe() {
  env -i PATH="$PATH" HOME="$(mktemp -d)" FRIDAY_NO_TELEMETRY=1 FRIDAY_NO_TOOL_UPDATES=1 FRIDAY_NO_PTY_INSTALL=1 FRIDAY_PTY_BASE="${FRIDAY_PTY_BASE:-}" "$@"
}
case "$action" in
  check)
    safe node --import tsx planeo/checks/check-pty.mjs
    safe node --import tsx planeo/checks/verify.mjs
    safe node --import tsx --import ./test/css.mjs --test --test-force-exit test/{planeo-*,human-terminal,terminal-tabs,terminal-line,screen-record,screen-words,screen-commands,screen-place}.test.ts
    safe node --import tsx planeo/checks/seed.mjs ;;
  preview) safe node --import tsx planeo/launch.mjs preview "$@" ;;
  remote)
    if [[ $# -eq 0 || "$1" = stub ]]; then
      safe node --import tsx planeo/launch.mjs remote stub
    else
      exec node --import tsx planeo/launch.mjs remote "$@"
    fi ;;
  mcp) exec node planeo/remote/mcp.mjs "$@" ;;
  init|validate|start|choose-file) exec node --import tsx planeo/launch.mjs "$action" "$@" ;;
  *) echo 'Usage: bash planeo/run.sh install | check | preview [AWS|Google|Azure] | init /new-pilot | choose-file /pilot /credentials | validate /pilot | start /pilot [local|enterprise] | remote [stub|/gateways.json] | mcp CREW stub|/gateways.json [port /local-token-file]' ;;
esac
