#!/usr/bin/env bash
# Read the same platform pins and values used by the Planeo rehearsal. No cluster access.
set -euo pipefail
umask 077
: "${PLANEO_INFRA:?Set PLANEO_INFRA to a trusted platform checkout}"
: "${FRIDAY:?Set FRIDAY to a trusted Friday pilot checkout}"
R0_DIR="$PLANEO_INFRA/tests/rehearsals/kagent-1.0"
CACHE="$(mktemp -d "${TMPDIR:-/tmp}/planeo-render.XXXXXXXX")"
export HOME="$CACHE" R0_CACHE="$CACHE" KUBECONFIG="$CACHE/unused"
echo "Private rendering directory $CACHE"
# shellcheck source=/dev/null
source "$R0_DIR/lib.sh"

render_pinned() {
    local repo="$1" name="$2" version="$3" hash="$4" ns="$5" release="$6" tgz
    shift 6
    tgz="$(pull_chart "$repo" "$name" "$version" "$hash")"
    helm template "$release" "$tgz" -n "$ns" --kube-version 1.37.0 "$@" > "$CACHE/$name.yaml"
    printf '%s %s rendered objects\n' "$name" "$(grep -c '^kind:' "$CACHE/$name.yaml")"
}

render_pinned "$KAGENT_CHART_REPO" kagent-crds "$KAGENT_VERSION" "$KAGENT_CRDS_SHA256" kagent kagent-crds
render_pinned "$KAGENT_CHART_REPO" kagent "$KAGENT_VERSION" "$KAGENT_SHA256" kagent kagent \
    -f "$R0_DIR/values/kagent.yaml" --set "substrateWorkerPool.workerImage=$SUBSTRATE_WORKER_IMAGE" \
    --set "providers.openAI.config.baseUrl=http://mockllm.r0-llm.svc.cluster.local:8090/v1"
render_pinned "$SUBSTRATE_CHART_REPO" substrate-crds "$SUBSTRATE_VERSION" "$SUBSTRATE_CRDS_SHA256" \
    "$SUBSTRATE_NS" substrate-crds
render_pinned "$SUBSTRATE_CHART_REPO" substrate-podcert "$SUBSTRATE_VERSION" "$SUBSTRATE_PODCERT_SHA256" \
    "$PODCERT_NS" substrate-podcert -f "$R0_DIR/values/substrate-podcert.yaml"
render_pinned "$SUBSTRATE_CHART_REPO" substrate-atelet "$SUBSTRATE_VERSION" "$SUBSTRATE_ATELET_SHA256" \
    "$SUBSTRATE_NS" substrate-atelet -f "$R0_DIR/values/substrate-atelet.yaml"
render_pinned "$SUBSTRATE_CHART_REPO" substrate "$SUBSTRATE_VERSION" "$SUBSTRATE_SHA256" \
    "$SUBSTRATE_NS" substrate -f "$R0_DIR/values/substrate.yaml"
render_pinned "$CNPG_CHART_REPO" cloudnative-pg "$CNPG_CHART_VERSION" "$CNPG_CHART_SHA256" cnpg-system cnpg

tar -xzf "$CACHE/charts/kagent-crds-$KAGENT_VERSION.tgz" -C "$CACHE" kagent-crds/templates
bash "$FRIDAY/planeo/kind/lab.sh" render > "$CACHE/roster.json"
python3 "$FRIDAY/planeo/kind/validate.py" "$CACHE/kagent-crds/templates" < "$CACHE/roster.json"
echo "Templates and schemas only. Do not apply these files. Use the platform rehearsal for installation."
