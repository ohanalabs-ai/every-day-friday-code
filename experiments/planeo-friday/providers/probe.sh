#!/usr/bin/env bash
# Optional live, billable, one-message CLI checks. Never invoked by the installer.
set -euo pipefail
umask 077
[[ "${1:-}" = --send ]] || { echo 'Usage: bash providers/probe.sh --send claude [/absolute/profile.json] | --send codex'; exit 2; }
[[ "$#" -ge 2 && "$#" -le 3 ]] || exit 2
choice=$2
cfg="${3:-}"
scratch="$(mktemp -d)"
cd "$scratch"
trap 'rm -f "$scratch/reply" "$scratch/diagnostic"; rmdir "$scratch" 2>/dev/null || true' EXIT
prompt="Reply with only the exact string PLANEO_OK. Do not use tools or read any files."
echo 'Sending one synthetic prompt to the selected CLI. Normal billing can apply.'
ok=no
if [[ "$choice" = claude ]]; then
  set -- claude
  if [[ -n "$cfg" ]]; then
    [[ "$cfg" = /* && -f "$cfg" ]] || { echo 'Expected an existing absolute file.'; exit 2; }
    set -- "$@" --settings "$cfg"
  fi
  if "$@" --tools "" --strict-mcp-config --disable-slash-commands --no-session-persistence --max-turns 1 -p "$prompt" >reply 2>diagnostic; then ok=yes; fi
elif [[ "$choice" = codex && -z "$cfg" ]]; then
  if codex -a never exec --ephemeral --sandbox read-only --skip-git-repo-check --output-last-message "$scratch/reply" "$prompt" >/dev/null 2>diagnostic; then ok=yes; fi
else
  echo 'Expected claude [file] or codex'
  exit 2
fi
if [[ "$ok" = yes && -f reply && "$(tr -d '\r\n' <reply)" = PLANEO_OK ]]; then
  echo 'PASS response only. Verify the provider, account and deployment in your admin logs and repeat in Friday.'
else
  echo 'INCONCLUSIVE. Check CLI flags, login, provider, deployment, region and permissions locally. Output suppressed.'
  exit 1
fi
