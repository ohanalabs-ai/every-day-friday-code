# Run two crews on public kind, kagent and Substrate

This is a disposable **transport test** for a partner laptop. No Planeo repository, credentials, remote model or production kubeconfig is needed. The [kagent](https://github.com/kagent-dev/kagent/releases/tag/v1.0.2) development installer supplies the database, pod certificates, snapshot infrastructure, controller and Substrate. The fixture uses the Go ADK with [mockllm](https://github.com/kagent-dev/mockllm) on the cluster network. The model name is a test label. The only intended responses are fixed acknowledgements. The public stack uses development defaults, including local controller access. Keep it on a single-user workstation with loopback networking, disposable data and no external ingress. Never expose this controller to the Internet.

## 1. Preview without a cluster

Use a recent Bash, Python 3.11+, curl, shasum and Helm 3.19 on Linux or macOS (amd64 or arm64). Install on a trusted workstation. Allow downloads from GitHub, GHCR, Docker Hub, the Go module proxy and your Python mirror. Use the root of the checkout or extracted handoff. Choose fresh, absolute, user-owned locations. The script downloads the kagent 1.0.2 CLI and checks its platform SHA-256 on every use. Inspect the installer and chart sources before deploying.

```bash
umask 077
export PLANEOLAB_STATE="$(mktemp -d "$HOME/.planeo-kind.XXXXXXXX")"
python3 -m venv "$PLANEOLAB_STATE/venv"
source "$PLANEOLAB_STATE/venv/bin/activate"
python3 -m pip install PyYAML jsonschema
bash planeo/kind/partner.sh render
```

Keep the state path for every later step. Inspect `plan.*/export`, the six Helm renders, `model.json` and `agents.json` in it. Expect **105 objects** across kagent CRDs, Substrate CRDs, pod certificates, atelet, Substrate and kagent (8, 3, 6, 7, 52, 29). The final line validates **30 more resources** against the v1alpha3 schemas. The script checks the model endpoint, gVisor worker image and sandbox class. It never installs on render. The four fixture resources are separate. Chart versions are pinned by tag. Mirror and verify digests before a controlled deployment.

## 2. Start the local cluster

Use a local Docker daemon with functioning delegated cgroups and a Unix socket, kind 0.33.0 and kubectl matching Kubernetes 1.37. Select the intended local Docker context. Leave remote Docker, BUILDKIT_HOST and BUILDX_BUILDER overrides unset. Reserve enough CPU, RAM and disk for the single Linux node, workers, PostgreSQL and images. A desktop VM may need more resources. Avoid production sign-ins for this experiment. Confirm `kind get clusters` has no `planeo-lab`.

```bash
docker info
kind version
kubectl version --client
kind get clusters
bash planeo/kind/partner.sh up
bash planeo/kind/partner.sh status
bash planeo/kind/partner.sh test
```

`up` creates only `kind-planeo-lab`, writes a separate kubeconfig and pins the kube-system UID. It builds the public mockllm v0.1.0 fixture, loads it into kind, installs kagent 1.0.2 and Substrate 1.1.0-rc.5, checks for the pool and model, then server-validates and applies the roster. Each crew gets one Harness, AgentTemplate and Agent per DE, Principal, GitHub, Kubernetes and Docker role. Harnesses have distinct snapshot prefixes. Match `Ready 10` to the current generation. `test` manages its own short-lived loopback port-forward and sends two A2A 1.0 SendMessage requests per agent. Expect ten PASS lines, identical context within each pair and **different** task IDs. Acknowledgements alone do not show memory, model quality, tool execution, tenant isolation or actual kernel confinement.

```bash
bash planeo/kind/partner.sh call demo-website kubernetes-engineer
bash planeo/kind/partner.sh call demo-presentation principal-engineer
```

These calls accept only roster members and derive the fixed ticket and marker on the host. Expect JSON containing `marker_only: true`, a task ID and `FIXTURE ACK VOTE-18/kubernetes-engineer` or `FIXTURE ACK SHOP-42/principal-engineer`. An optional `bash planeo/kind/partner.sh forward` opens 127.0.0.1:18943 for manual local inspection until Ctrl+C. Neither test nor call requires this port.

## 3. Diagnose and remove

For startup errors, inspect only the lab. If the installation failed after ownership was recorded, fix image access or resources and use `bash planeo/kind/partner.sh resume`. The installer will rerun on that owned lab. Preserve evidence on failure. Do not override cluster identity, a stale readiness condition or a refusal to install.

```bash
kubectl --kubeconfig "$PLANEOLAB_STATE/kubeconfig" --context kind-planeo-lab get pods -A
kubectl --kubeconfig "$PLANEOLAB_STATE/kubeconfig" --context kind-planeo-lab -n kagent get agents.api.kagent.dev
kubectl --kubeconfig "$PLANEOLAB_STATE/kubeconfig" --context kind-planeo-lab -n kagent get workerpools.ate.dev kagent-default -o yaml
```

On a successful smoke test, verify that Docker still points to your disposable local daemon, check `status` again and save any results. **Only when intentionally deleting this disposable cluster**, run `kind delete cluster --name planeo-lab --kubeconfig "$PLANEOLAB_STATE/kubeconfig"`. State, downloaded images and logs are retained. Use a fresh directory next time.

## Verified boundary

The six actual charts rendered and 30 roster objects passed local schema checks. The real mockllm binary recognized all ten markers locally. Synthetic transport tests covered paired context reuse, task changes, one explicitly rejected request retry, stale status, port-forward cleanup and state checks. The cloud Docker daemon lacked delegated cgroups, so live cluster creation, image availability across architectures, admission, readiness, gVisor execution and actual A2A remain to be confirmed on a workstation. Do not count this as a successful cluster run. Compare the separate private infrastructure runbook in the original pilot only when access is authorized. This public path uses the bundled development database and synthetic model.
