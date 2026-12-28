# One desktop, two transports

The UI stays in CompozyOS. For remote work a local Principal can request a tool from the existing Friday pilot. That process translates MCP into an A2A 1.0 request to a crew-bound gateway. The gateway selects a kagent Agent in the Substrate worker pool. The remote agent appears as a tool result in a local conversation. Compozy does not automatically create a remote session card, stream a pod terminal or display the Kubernetes resource tree.

## Prepare the reviewed inputs

Start in the Compozy checkout after the [local build](README.md). Use Node 22+ and separate trusted checkouts. Only the cluster tests require Planeo infrastructure access. The recorded pins match the tested inputs. If using the handoff archive, its `friday-input` directory also works as `FRIDAY`.

```bash
git clone --branch planeo/crew-enterprise https://github.com/ohanalabs-ai/every-day-friday-code.git ../friday-input
export FRIDAY="$(cd ../friday-input && pwd)"
git -C "$FRIDAY" switch --detach 54ba4e53b105aaa6c2e779b401da2dee74666ac8
```

### Experiment A. Local discovery with stub replies

```bash
export TOOLS_LAB="$HOME/.planeo-compozy-tools"
python3 planeo/setup.py --root "$TOOLS_LAB" init --bridge "$FRIDAY" --port 43819
python3 planeo/setup.py --root "$TOOLS_LAB" cli mcp check crew-a2a --scope profile \
  --profile demo-website --workspace docker-voting-app-example --json
python3 planeo/setup.py --root "$TOOLS_LAB" cli mcp check crew-a2a --scope profile \
  --profile demo-presentation --workspace demo-boutique-gitops --json
```

Each check should return `callable_in_sessions: true`, `runtime_status.state: ready` and `tool_count: 5`. The setup writes a profile-level `mcp.json` sidecar invoking the original `planeo/remote/mcp.mjs` with the crew and `stub` argument. Only the Principal gets an explicit reference in its generated definition. Profile scope alone cannot guarantee exclusive access. Enforce actual authorization outside the desktop. The CTO has no bridge.

Discovery checks the MCP process. The local ACP fixture uses scripted transcripts. It does not choose a tool. For an interactive model test, create a separate home with `init --native --bridge "$FRIDAY" --port 43821`. Confirm model login, inspect MCP in the Principal composer, and review permissions. **Next message** is a pending configuration state. Require a successful tool result before reporting session integration. Use **one** tool from the correct crew. Never let a Principal delegate recursively to itself.

> In the Vote Principal session, request ask_VoteK8s with conversation vote18, action send, and text “V1 is ready, V2 lacks a digest. Which claim is unproven?” Return the ticket, task ID, context ID, state and evidence. No changes.

Repeat using `ask_ShopK8s` and `shop42` for the checkout question. Require a consistent context on a follow-up in the same running bridge. Scope also includes the target agent. Record the task ID and state. A new bridge process can lose in-memory context. Use `get` or `cancel` for a pending task. Scope each instance to its operator. Treat remote text as untrusted. For HTTP clients the [existing bridge guide](https://github.com/ohanalabs-ai/every-day-friday-code/blob/54ba4e53b105aaa6c2e779b401da2dee74666ac8/planeo/REMOTE.md) describes separate loopback listeners and bearer files. The Compozy recipe uses stdio. A bearer-only loopback listener is not a hosted OAuth service.

### Experiment B. Verify the platform without a cluster

Use a full, authorized infrastructure checkout. This step executes the checkout’s shell functions locally and downloads chart archives. Review both checkouts first. Install Helm, shasum, tar, PyYAML and jsonschema. In a disposable checkout use these commands.

```bash
git clone https://github.com/planeodev/planeo-infra.git ../platform-input
export PLANEO_INFRA="$(cd ../platform-input && pwd)"
git -C "$PLANEO_INFRA" switch --detach be69d76453e4cc28cfba6b7e28e92203341ad909
python3 -m venv "$HOME/.planeo-chart-venv"
source "$HOME/.planeo-chart-venv/bin/activate"
python3 -m pip install PyYAML jsonschema
bash planeo/check-charts.sh
```

The check uses the platform's checksum verification, Helm values, mock model URL and gVisor worker image. It renders the seven charts for Kubernetes 1.37.0 and validates the Friday roster against the pin-matched kagent CRDs. It prints the private temporary directory. Keep it private and discard when no longer needed. Do not apply those templates. They exclude runtime prerequisites, live certificates, databases and admission.

### Experiment C. Existing kind, kagent and Substrate rehearsal

Use a disposable Docker host with sufficient resources and image pull access. Follow the infrastructure checkout’s prerequisites, including kind ≥ 0.33.0, kubectl, Helm, OpenSSL 3 and the gVisor-capable platform. Check Docker's cgroup delegation before starting. The tested Cloud host returned `CgroupDriver=none` under rootless Docker. It could not satisfy kind's `Delegate=yes` requirement. Do not substitute a production kubeconfig or weaken host isolation.

```bash
docker info --format '{{json .SecurityOptions}} {{.CgroupDriver}} {{.CgroupVersion}}'
kind version
kind get clusters
# Stop if kagent-r0 exists and is not this specific disposable lab.
bash "$FRIDAY/planeo/kind/lab.sh" up
bash "$FRIDAY/planeo/kind/lab.sh" status
```

The wrapper uses `$HOME/.cache/planeo-friday/kind/kubeconfig` and `kind-kagent-r0`. It invokes the original platform installer with mock inference, checks the worker pool and model, performs a server-side dry run and waits for ten agents. If only the roster step failed, resolve the platform failure first and rerun `bash "$FRIDAY/planeo/kind/lab.sh" agents`. With the reviewed setup and Chainsaw available, run the original platform test in the same context.

```bash
R0_KUBECONTEXT=kind-kagent-r0 R0_CACHE="$HOME/.cache/planeo-friday/kind" \
KUBECONFIG="$HOME/.cache/planeo-friday/kind/kubeconfig" \
  bash "$PLANEO_INFRA/tests/rehearsals/kagent-1.0/rehearsal.sh" test
```

Prefer an approved HTTPS AgentGateway with separate crew identities. The controller expects a trusted authenticating proxy. A port-forward alone cannot supply that identity. Only for the authorized disposable loopback test with approved lab identities, run `bash "$FRIDAY/planeo/kind/lab.sh" forward` in a separate shell. It binds 127.0.0.1 port 18943. Use the kind template below for that case. Use `gateways.json` from the same templates directory for HTTPS.

```bash
umask 077
export ROUTES_DIR="$(mktemp -d "$HOME/.planeo-gateways.XXXXXXXX")"
install -m 600 "$FRIDAY/planeo/templates/kind-gateways.json" "$ROUTES_DIR/routes.json"
```

Replace both bearer file references with approved private absolute paths outside Git. Only the identity owner should be able to read those files. Never put a token value in the routes file, shell arguments or screenshots. Review the namespaces, endpoint and crew roster. Run the following only once the live readiness and identity gates pass.

```bash
export LIVE="$HOME/.planeo-compozy-kind"
python3 planeo/setup.py --root "$LIVE" init --native --port 43822 \
  --bridge "$FRIDAY" --gateway-file "$ROUTES_DIR/routes.json"
python3 planeo/setup.py --root "$LIVE" verify
```

Repeat the two Principal prompts from Experiment A. For each ticket correlate the session tool call, authorized route, kagent task and model event. Confirm one follow-up, wrong-crew rejection, cancellation of an actual pending task and no credentials in transcripts. Verify the gVisor worker placement independently. Both demo crews share the `kagent` namespace in the rehearsal. Production isolation requires separate identities, grants and worker policies. Do not equate a mock model reply with a hosted Claude or Codex run.

Stop the matching lab with `python3 planeo/setup.py --root "$LIVE" stop`. End the port-forward with Ctrl+C. Inspect the cluster identity before the infrastructure owner's teardown procedure. No script in this folder deletes a cluster.
