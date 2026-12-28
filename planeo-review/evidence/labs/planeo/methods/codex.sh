#!/usr/bin/env bash
# Operator supplies an existing trusted local Responses endpoint and a disposable new home.
set -eu
umask 077
: "${LAB_PORT:?Local loopback port required}"
: "${CODEX_BIN:?Absolute path to vetted Codex executable required}"
: "${SKILL_LAB:?New private absolute directory outside the OS temporary directory required}"
[[ "$LAB_PORT" =~ ^[1-9][0-9]{0,4}$ && "$LAB_PORT" -lt 65536 && "$SKILL_LAB" = /* && "$CODEX_BIN" = /* ]]
mkdir -m 700 "$SKILL_LAB"
dir="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$SKILL_LAB/.codex/skills" "$SKILL_LAB/review"
case "${1:-skill}" in
    skill) cp -R "$dir/skills/planeo-staff" "$SKILL_LAB/.codex/skills/"; prefix='Use $planeo-staff. ';;
    plain) prefix="";;
    *) exit 2;;
esac
cat > "$SKILL_LAB/.codex/config.toml" <<EOF
model_provider = "planeo_local"
model = "model.gguf"
sandbox_mode = "read-only"
approval_policy = "never"
model_context_window = 12000
[analytics]
enabled = false
[model_providers.planeo_local]
name = "Planeo loopback"
base_url = "http://127.0.0.1:$LAB_PORT/v1"
wire_api = "responses"
requires_openai_auth = false
request_max_retries = 0
stream_max_retries = 0
EOF
cd "$SKILL_LAB/review"
printf '%s\n' "${prefix}Choose only the necessary specialists for VOTE-18 in demo-website. The PR changes Dockerfile and CODEOWNERS. Roles are github for ownership, k8s for readiness, docker for image. Return only a comma-separated list of the roles and a method. No tool calls, no execution." |
  env -i PATH="$PATH" HOME="$SKILL_LAB" CODEX_HOME="$SKILL_LAB/.codex" "$CODEX_BIN" exec \
    --sandbox read-only --web-search disabled --no-read-memories --no-subagents \
    --ephemeral --skip-git-repo-check --json -
