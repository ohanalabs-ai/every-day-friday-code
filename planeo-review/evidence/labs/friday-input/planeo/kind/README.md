# Local kind rehearsal with kagent and Substrate

This optional path requires an authorized local checkout of Planeo’s infrastructure repository. Its existing `tests/rehearsals/kagent-1.0/rehearsal.sh` installs the platform. This fork contains the adapter and demo resources. It does not redistribute private platform code, credentials or images. If you lack that checkout, run `bash planeo/run.sh remote stub` for the protocol demonstration.

## Before starting

Use a disposable Docker host with kind 0.33.0 or newer, kubectl, Helm, OpenSSL 3, curl and Node 22+. Follow the infrastructure checkout’s requirements for architecture, image pull access, gVisor, available space and Kubernetes. Rootless Docker needs systemd cgroup delegation. Use a clean host without an existing `kagent-r0` cluster. No production kubeconfig or model key is necessary.

Review the platform checkout’s own revision, bootstrap script and `versions.env` before execution. At inspection the version file selected kagent 1.0.2 and Substrate 1.1.0-rc.5. The wrapper consumes the checkout’s pins. It disables the optional real OpenAI key override and uses the in-cluster mock model. The wrapper refuses pre-existing clusters that do not belong to its cache. For server-side commands it pins the loopback context `kind-kagent-r0` and sets a separate kubeconfig under `$HOME/.cache/planeo-friday/kind`.

```bash
export PLANEO_INFRA="$HOME/dev/github.com/planeodev/planeo-infra"
bash planeo/kind/lab.sh render
bash planeo/kind/lab.sh up
bash planeo/kind/lab.sh status
```

`up` invokes the reviewed infrastructure rehearsal, checks for the platform fixtures, applies a server-side dry run, creates the agents and waits for readiness. If the underlying setup succeeded but the demo apply failed, inspect the errors, correct the dependencies and rerun `bash planeo/kind/lab.sh agents`. No cluster is automatically deleted.

The [renderer](render.mjs) builds ten Harness, ten AgentTemplate and ten Agent resources using the v1alpha3 API. Each specialist receives its synthetic role, one pinned runtime image, a distinct snapshot location and the rehearsal’s model configuration. No external tools or broad Kubernetes grants are attached. The kind pool is namespace-local. For this lab only, both crews run in `kagent` with crew-prefixed agent names. This does not provide tenant separation. Use separate namespaces, grants, workers and gateway policies for deployed crews.

## Exercise the IDE

1. Verify the ten agents are Ready. Run the platform’s own session test if Kyverno Chainsaw is available. Confirm that the endpoint, authentication and request body match its installed version.
2. Prefer a verified HTTPS AgentGateway with separate crew grants and the [remote guide](../REMOTE.md). The rehearsal’s trusted-proxy controller requires an authenticating edge. A basic installation alone is insufficient for end-user identity.
3. For a disposable local lab with an approved trusted-proxy test identity only, `bash planeo/kind/lab.sh forward` binds the controller to `127.0.0.1:18943`. Use only dedicated test bearers. Never use a production token on a local tunnel. In another terminal, copy [the kind template](../templates/kind-gateways.json) outside Git, provision the approved test bearer files and run the following.

```bash
mkdir -p -m 700 "$HOME/.config/planeo"
install -m 600 planeo/templates/kind-gateways.json "$HOME/.config/planeo/kind-gateways.json"
bash planeo/run.sh remote "$HOME/.config/planeo/kind-gateways.json"
```

The special `kindLab` binding allows only the designated loopback port, namespace and roster prefixes. The same configuration works with the MCP command. Verify both the task result and a matching model or mock-model event. Repeat under the same context. Stop the app and port-forward with Ctrl+C. Use the infrastructure team’s teardown procedure only after verifying the cluster identity and that no one needs its data.

## Offline check

With a local upstream kagent v1.0.2 checkout, PyYAML and jsonschema, run the structural validation without contacting any cluster.

```bash
node planeo/kind/render.mjs "example.invalid/harness@sha256:$(printf '%064d' 0)" |
  python3 planeo/kind/validate.py "$KAGENT_SOURCE/helm/kagent-crds/templates"
```

The synthetic image is for validation only. This checks resource shapes against [kagent CRDs](https://github.com/kagent-dev/kagent/tree/v1.0.2/helm/kagent-crds/templates). It cannot prove admission, reconciliation, worker isolation, A2A authentication or model execution.
