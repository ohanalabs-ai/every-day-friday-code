#!/usr/bin/env bash
# Separate patched cache for the human-terminal trial. No published fork needed.
set -euo pipefail
export PLANEO_TERMINAL_BUILD=1
exec bash "$(dirname "$0")/profiles.sh" "$@"
