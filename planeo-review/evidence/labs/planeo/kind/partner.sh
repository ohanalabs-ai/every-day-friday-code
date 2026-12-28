#!/usr/bin/env bash
# Disposable local cluster only. No private checkout, model key or running Planeo service required.
set -euo pipefail
umask 077
dir="$(cd "$(dirname "$0")" && pwd)"
state="${PLANEOLAB_STATE:-$HOME/.local/state/planeo-kind-lab}"
[[ "$state" = /* && "$state" != *:* && "$state" != *$'\n'* ]] || {
    echo 'Choose a single absolute state directory without colons or newlines.' >&2; exit 2
}
python3 - "$state" <<'PY'
import os
from pathlib import Path
import sys

state = Path(sys.argv[1])
state.mkdir(parents=True, exist_ok=True, mode=0o700)
info = state.lstat()
if state.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
    raise SystemExit("Choose a private, non-symlink lab directory owned by you (mode 0700).")
for name in ("kubeconfig", "owned", "agents.json", "model.json", "kagent", "kagent.tmp"):
    path = state / name
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise SystemExit("Unexpected file or link in lab state: " + name)
PY
# kagent spawns Helm separately. Do not inherit cluster/credential overrides.
for key in "${!HELM_KUBE@}"; do unset "$key"; done
unset KUBERNETES_SERVICE_HOST KUBERNETES_SERVICE_PORT KUBERNETES_MASTER
export KIND_EXPERIMENTAL_PROVIDER=docker
name=planeo-lab
export KUBECONFIG="$state/kubeconfig"
export HELM_CACHE_HOME="$state/helm/cache" HELM_CONFIG_HOME="$state/helm/config" HELM_DATA_HOME="$state/helm/data"
unset HELM_REGISTRY_CONFIG HELM_REPOSITORY_CONFIG HELM_REPOSITORY_CACHE HELM_NAMESPACE
export OPENAI_API_KEY=offline-lab-placeholder
k() { kubectl --kubeconfig "$KUBECONFIG" --context "kind-$name" "$@"; }
local_docker() {
    local endpoint="${DOCKER_HOST:-}"
    if [[ -n "${BUILDKIT_HOST:-}${BUILDX_BUILDER:-}" || ( -n "$endpoint" && "$endpoint" != unix:///* ) ]]; then
        echo 'Unset remote Docker and custom builder overrides before using this lab.' >&2; exit 1
    fi
    if [[ -z "$endpoint" || -n "${DOCKER_CONTEXT:-}" ]]; then
        endpoint="$(docker context inspect --format '{{.Endpoints.docker.Host}}')"
    fi
    [[ "$endpoint" == unix:///* ]] || { echo 'Select a local Docker Unix socket.' >&2; exit 1; }
}
check_cluster() {
    local_docker
    [[ -s "$state/owned" && -s "$KUBECONFIG" ]] || { echo 'No recorded lab.' >&2; exit 1; }
    [[ "$(kubectl config current-context)" == "kind-$name" ]]
    kind get kubeconfig --name "$name" | cmp -s - "$KUBECONFIG" || { echo 'Cluster identity changed.' >&2; exit 1; }
    [[ "$(k config view --minify -o jsonpath='{.clusters[0].cluster.server}')" =~ ^https://127\.0\.0\.1:[0-9]+$ ]]
    [[ "$(k get namespace kube-system -o jsonpath='{.metadata.uid}')" == "$(cat "$state/owned")" ]]
}
cli() {
    local os arch target hash
    os="$(uname -s | tr '[:upper:]' '[:lower:]')"
    case "$(uname -m)" in x86_64) arch=amd64;; arm64|aarch64) arch=arm64;; *) exit 2;; esac
    target=kagent-$os-$arch
    case "$target" in
        kagent-darwin-amd64) hash=5817df641eec5bd4c8792b82fc43bbd30c97c0616e22e1fd793d27cfdefa142a;;
        kagent-darwin-arm64) hash=01fdea62bde489cd36a8d2b100a8ec7361958718be43f9e2773cf6a818fe47d9;;
        kagent-linux-amd64) hash=48f647fbb50fe478a8eebf8ad3fb8d16af3f432480e08906144e013c24ae8c2b;;
        kagent-linux-arm64) hash=22c85a900d37a4bfb9657ac6517a81d8dd157bb4ce5457ce00cf84b605161af4;;
        *) exit 2;;
    esac
    if [[ ! -f "$state/kagent" ]]; then
        curl -fsSL --retry 2 "https://github.com/kagent-dev/kagent/releases/download/v1.0.2/$target" -o "$state/kagent.tmp"
        echo "$hash  $state/kagent.tmp" | shasum -a 256 -c -
        mv "$state/kagent.tmp" "$state/kagent"
    fi
    echo "$hash  $state/kagent" | shasum -a 256 -c - >/dev/null
    chmod 700 "$state/kagent"
    "$state/kagent" --config "$dir/public.yaml" "$@"
}
generate() {
    python3 "$dir/roster.py" agents > "$state/agents.json"
    python3 "$dir/roster.py" model > "$state/model.json"
    cli config validate
}
install_lab() {
    check_cluster
    generate
    docker build -t planeo.local/mockllm:v0.1.0 "$dir/mock"
    kind load docker-image --name "$name" planeo.local/mockllm:v0.1.0
    k apply -f "$state/model.json"
    k -n lab-model rollout status deployment/mockllm --timeout=3m
    cli install --profile minimal
    check_cluster
    k -n kagent get workerpools.ate.dev kagent-default
    k -n kagent get modelconfigs.api.kagent.dev default-model-config
    k apply --dry-run=server -f "$state/agents.json"
    k apply -f "$state/agents.json"
    k -n kagent wait --for=condition=Ready agents.api.kagent.dev -l lab=planeo --timeout=15m
    k -n kagent get agents.api.kagent.dev -l lab=planeo -o json | python3 "$dir/check.py" ready
}
case "${1:-status}" in
    render)
        generate
        run="$(mktemp -d "$state/plan.XXXXXXXX")"
        cli install --profile minimal --dry-run --output-dir "$run/export"
        python3 "$dir/check.py" render "$state" "$run"
        ;;
    up)
        for bin in kubectl kind docker curl shasum helm python3; do command -v "$bin" >/dev/null; done
        local_docker
        generate
        clusters="$(kind get clusters)"
        if [[ -e "$KUBECONFIG" || -e "$state/owned" ]] || grep -qx "$name" <<<"$clusters"; then
            echo 'Existing cluster or state. Inspect and use resume only for the owned lab.' >&2; exit 1
        fi
        kind create cluster --name "$name" --config "$dir/cluster.yaml" --kubeconfig "$KUBECONFIG" --wait 5m
        k get namespace kube-system -o jsonpath='{.metadata.uid}' > "$state/owned"
        install_lab
        ;;
    resume) install_lab ;;
    status) check_cluster; k -n kagent get agents.api.kagent.dev -l lab=planeo -o json | python3 "$dir/check.py" ready ;;
    forward) check_cluster; k -n kagent port-forward --address 127.0.0.1 service/kagent-controller 18943:8083 ;;
    call)
        check_cluster
        k -n kagent get agents.api.kagent.dev -l lab=planeo -o json | python3 "$dir/check.py" ready >&2
        exec python3 "$dir/check.py" call "${2:-}" "${3:-}"
        ;;
    test)
        check_cluster
        k -n kagent get agents.api.kagent.dev -l lab=planeo -o json | python3 "$dir/check.py" ready
        exec python3 "$dir/check.py" smoke
        ;;
    *) echo 'Choose render, up, resume, status, forward, call or test.' >&2; exit 2 ;;
esac
