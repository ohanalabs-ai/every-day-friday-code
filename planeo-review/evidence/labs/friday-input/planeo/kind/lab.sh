#!/usr/bin/env bash
# Uses the operator's reviewed infrastructure checkout. Never inherits a cluster context.
set -euo pipefail
umask 077
cd "$(dirname "$0")/../.."
action="${1:-status}"
root="${PLANEO_INFRA:?Point PLANEO_INFRA at your reviewed Planeo infrastructure checkout}"
recipe="$root/tests/rehearsals/kagent-1.0"
[[ -r "$recipe/rehearsal.sh" && -r "$recipe/versions.env" ]] || { echo "Missing platform rehearsal." >&2; exit 1; }
ctx=kind-kagent-r0
export R0_CACHE="$HOME/.cache/planeo-friday/kind"
mkdir -p "$R0_CACHE"
export KUBECONFIG="$R0_CACHE/kubeconfig"
unset R0_OPENAI_API_KEY R0_KUBECONTEXT
image="$(sed -nE 's/^KAGENT_HARNESS_IMAGE="([^"]+)".*/\1/p' "$recipe/versions.env")"
k(){ kubectl --kubeconfig "$KUBECONFIG" --context "$ctx" "$@"; }
require_lab(){
  [[ -f "$R0_CACHE/owned" && -s "$KUBECONFIG" ]] || { echo "Start this isolated lab with up first." >&2; exit 1; }
  [[ "$(k config view --minify -o 'jsonpath={.clusters[0].cluster.server}')" =~ ^https://127\.0\.0\.1:[0-9]+$ ]] || { echo 'Expected the loopback kind API.' >&2; exit 1; }
  k -n r0-client get pod grpcurl >/dev/null
  k -n kagent get workerpools.ate.dev kagent-default >/dev/null
  k -n kagent get modelconfigs.api.kagent.dev default-model-config >/dev/null
}
case "$action" in
  up)
    for bin in docker kind kubectl helm openssl curl node; do command -v "$bin" >/dev/null || { echo "Missing $bin" >&2; exit 1; }; done
    clusters="$(kind get clusters)"
    if grep -qx kagent-r0 <<<"$clusters"; then
      [[ -f "$R0_CACHE/owned" && -s "$KUBECONFIG" ]] || { echo 'Existing kagent-r0 is not owned by this lab.' >&2; exit 1; }
      kind get kubeconfig --name kagent-r0 | cmp -s - "$KUBECONFIG" || { echo 'Existing cluster identity changed. Stop and inspect it.' >&2; exit 1; }
    else
      [[ ! -s "$KUBECONFIG" ]] || { echo 'Existing kubeconfig. Inspect before starting a fresh lab.' >&2; exit 1; }
      touch "$R0_CACHE/owned"
    fi
    bash "$recipe/rehearsal.sh" up
    require_lab
    bash planeo/kind/lab.sh agents ;;
  render) node planeo/kind/render.mjs "$image" ;;
  agents)
    require_lab
    node planeo/kind/render.mjs "$image" > "$R0_CACHE/roster.json"
    k apply --dry-run=server -f "$R0_CACHE/roster.json" >/dev/null
    k apply -f "$R0_CACHE/roster.json"
    k -n kagent wait --for=condition=Ready agents.api.kagent.dev -l app.kubernetes.io/part-of=planeo-friday --timeout=10m ;;
  status) require_lab; k -n kagent get agents.api.kagent.dev -l app.kubernetes.io/part-of=planeo-friday ;;
  forward) require_lab; k -n kagent port-forward --address 127.0.0.1 service/kagent-controller 18943:8083 ;;
  *) echo 'Use up, render, agents, status or forward.' >&2; exit 1 ;;
esac
