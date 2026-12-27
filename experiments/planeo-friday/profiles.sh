#!/usr/bin/env bash
# Mac/Linux pilot for the upstream #74 change. Run from a trusted extraction.
set -euo pipefail
umask 077
kit="$(cd "$(dirname "$0")" && pwd -P)"
sha=fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc
cache="$HOME/.cache/planeo-trials"
src="$cache/friday-$sha"
fork="${PLANEO_TERMINAL_BUILD:-0}"
if [[ "$fork" = 1 ]]; then
  patch="$kit/fork/planeo-terminal.patch"
  src="$cache/planeo-terminal-$sha"
fi
ptybase=""
if [[ "$fork" = 1 && "$(uname -s)" = Darwin ]]; then
  ptydir="$cache/planeo-pty-1.1.0"
  ptybase="$ptydir/package.json"
fi
action="${1:---help}"
root="${2:-}"
file="${3:-none}"
die(){ printf '%s\n' "$*" >&2; exit 1; }
case "$action" in
 --templates)
   target="$(mktemp -d "$HOME/.planeo-profiles.XXXXXXXX")"
   for f in "$kit"/providers/templates/*; do install -m 600 "$f" "$target/"; done
   printf '%s\n' "$target"; exit 0 ;;
 --install|--check|--preview) [[ $# -eq 1 ]] || die "No other arguments expected." ;;
 --prepare|--empty)
   [[ $# -ge 2 && $# -le 3 && "$root" = /* && ! -e "$root" && ! -L "$root" ]] || die 'Pass a NEW absolute pilot directory, then an optional absolute Claude settings path or none.'
   [[ "$file" = none || ( "$file" = /* && -f "$file" ) ]] || die 'Settings file must exist. Supply the absolute path or none.' ;;
 --live|--status)
   [[ $# -eq 2 && "$root" = /* && -f "$root/planeo-ready" && "$(cat "$root/planeo-friday-version")" = "$sha" ]] || die 'Use a separate --empty or --prepare profile first.' ;;
 *) echo 'bash profiles.sh --templates | --install | --check | --preview | --empty /new-pilot [/path/profile.json|none] | --prepare /new-pilot [/path/profile.json|none] | --status /pilot | --live /pilot'; exit 0 ;;
esac
node -e 'if (Number(process.versions.node.split(".")[0])<22) throw Error("Node 22+ required")'
# Keep the install and tests separate from normal login variables and npm config.
scratch="$(mktemp -d)"
clean(){ env -i PATH="$PATH" HOME="$scratch" FRIDAY_PTY_BASE="$ptybase" FRIDAY_NO_TELEMETRY=1 FRIDAY_NO_TOOL_UPDATES=1 FRIDAY_NO_PTY_INSTALL=1 FRIDAY_TEAMMATES_DRY=1 "$@"; }
if [[ "$action" = --install ]]; then
  network(){
    local var
    local values=("HOME=$scratch")
    for var in HTTPS_PROXY HTTP_PROXY NO_PROXY https_proxy http_proxy no_proxy NODE_EXTRA_CA_CERTS SSL_CERT_FILE GIT_SSL_CAINFO; do
      if [[ -n "${!var:-}" ]]; then values+=("$var=${!var}"); fi
    done
    clean "${values[@]}" "$@"
  }
  mkdir -p "$cache"
  if [[ ! -e "$src" ]]; then
    mkdir "$src"
    clean git -C "$src" init -q
  fi
  if ! clean git -C "$src" rev-parse --verify HEAD >/dev/null 2>&1; then
    network git -C "$src" fetch -q --no-tags --depth=1 https://github.com/splashxmoon/friday-code.git "$sha"
    clean git -C "$src" checkout -q --detach "$sha"
  fi
fi
[[ -d "$src" && ! -L "$src" ]] || die 'First run bash profiles.sh --install'
cd "$src"
[[ "$(clean git rev-parse HEAD)" = "$sha" ]] || die 'Unexpected revision.'
if [[ "$fork" = 1 ]]; then
  if [[ "$action" = --install ]] && clean git diff --quiet HEAD --; then
    clean git apply --check "$patch"
    clean git apply --index "$patch"
  fi
  clean git diff --quiet -- || die 'Unexpected working tree changes.'
  clean git diff --cached --full-index --binary HEAD | cmp -s - "$patch" || die 'Patch mismatch. Check the patch and use a fresh terminal cache.'
else
  clean git diff --quiet HEAD -- || die 'Modified checkout. Use a fresh cache.'
fi
if [[ "$action" = --install && ! -f .planeo-ready ]]; then
  # Run only after reviewing the pinned dependency graph. No package lifecycle scripts.
  network npm ci --ignore-scripts --omit=dev --no-audit --no-fund
  printf '%s\n' "$sha" >.planeo-ready
fi
[[ -f .planeo-ready && -d node_modules/tsx ]] || die 'Missing dependencies. Run bash profiles.sh --install'
if [[ -n "$ptybase" ]]; then
  if [[ "$action" = --install && ! -f "$ptydir/.ready" ]]; then
    mkdir -p "$ptydir"
    [[ ! -L "$ptydir" ]] || die 'Refusing a linked native module directory.'
    cp "$kit"/fork/mac-pty/package*.json "$ptydir/"
    (cd "$ptydir"; network npm ci --ignore-scripts --no-audit --no-fund)
    cpu="$(node -p process.arch)"
    case "$cpu" in arm64|x64) ;; *) die 'Unsupported macOS Node architecture.' ;; esac
    chmod 700 "$ptydir/node_modules/@homebridge/node-pty-prebuilt-multiarch/prebuilds/darwin-$cpu/spawn-helper"
    clean node --import tsx "$kit/fork/check-pty.mjs"
    touch "$ptydir/.ready"
  fi
  [[ -f "$ptydir/.ready" ]] || die 'Verified macOS PTY required. Run bash terminal.sh --install.'
fi
case "$action" in
  --install) echo "Installed pinned Friday source $sha. No provider credentials configured." ;;
  --check)
    if [[ "$fork" = 1 ]]; then
      clean node --import tsx "$kit/fork/check-pty.mjs"
      clean node --import tsx --test test/human-terminal.test.ts
    fi
    clean node --import tsx "$kit/providers/verify.mjs"
    clean node --import tsx "$kit/providers/seed25.mjs" --check ;;
  --preview) clean node --import tsx "$kit/providers/seed25.mjs" --view ;;
  --prepare|--empty|--status|--live)
    if [[ "$action" = --prepare ]]; then
      clean PLANEO_PREPARE="$root" node --import tsx "$kit/providers/seed25.mjs" --check
    fi
    clean node --import tsx "$kit/providers/configure.mjs" "$action" "$root" "$file" "$sha"
    if [[ "$action" = --live ]]; then
      echo 'Real local tools and login environment. Keep the entry link on this machine.'
      unset FRIDAY_JOIN FRIDAY_SERVICE FRIDAY_HOST FRIDAY_TEAMMATES_DRY FRIDAY_MESH_FILE FRIDAY_CLI
      export FRIDAY_PTY_BASE="$ptybase"
      export FRIDAY_HOME="$root/friday-data" FRIDAY_STATE_DIR="$root/runner"
      export FRIDAY_NO_TELEMETRY=1 FRIDAY_NO_TOOL_UPDATES=1 FRIDAY_RELAY=off FRIDAY_BUILTIN_TAILNET=0 FRIDAY_NO_PTY_INSTALL=1
      exec node bin/friday.mjs --no-open
    fi ;;
esac
