# Crew tools in the original CompozyOS desktop

Configure the same three read-only services on both crews. Each crew's five roles reference its profile definitions. The CTO gets no shared MCP references. A separate approved summary is the point of contact between crews. No UI changes or production login required.

## Reproduce on a disposable workstation

Use Python 3.11+, Git, Go 1.27.5 and the [PR 1 pilot](https://github.com/ohanalabs-ai/compozy/tree/9ce8dacebc8d075036b7603fde2b0fd172e94b23/planeo). This overlay is independent of the fork baseline. From this branch, if `planeo/setup.py` isn't already present, run `git fetch origin planeo/crew-lab` and `git worktree add --detach ../compozy-pilot 9ce8dacebc8d075036b7603fde2b0fd172e94b23`. Use `PILOT=../compozy-pilot` below. If you have both directories together, use `PILOT=.`.

```bash
export PILOT=../compozy-pilot
export LAB="$HOME/.planeo-tools-1"
export BIN="$HOME/.local/planeo-tools-bin"
mkdir -p -m 700 "$BIN"
(cd "$PILOT" && go build -o "$BIN/compozy" . && go build -o "$BIN/acpmock-driver" ./internal/testutil/acpmock/cmd/acpmock-driver)
export PATH="$BIN:$PATH"
python3 "$PILOT/planeo/setup.py" --root "$LAB" init --port 43911
python3 planeo/platform/tools.py --root "$LAB" install
python3 planeo/platform/tools.py --root "$LAB" verify
```

Optionally include `--bridge "$FRIDAY"` on `init` to retain the original five A2A tools explicitly on each Principal. This needs the reviewed Friday input and Node 22+. Use a fresh private root for every trial.

Open **http://127.0.0.1:43911/**. Select the owning profile before opening Sessions. Inspect the Principal and the agent definition for each specialist. Check the session composer’s MCP list on the next message. A pending server entry is not an invocation. CLI diagnostics show the effective profile and tool IDs. Before relying on a changed policy, create a fresh session with the updated definition. Existing sessions may retain the original agent snapshot.

```bash
python3 "$PILOT/planeo/setup.py" --root "$LAB" cli agent info vote-k8s --workspace docker-voting-app-example --profile demo-website --json
python3 "$PILOT/planeo/setup.py" --root "$LAB" cli mcp check shared-search --profile demo-website --scope profile --workspace docker-voting-app-example --json
```

For the **local fixture only**, the next command issues 30 individual, one-use approvals and invokes three tools per seeded session. Run it only on an isolated, trusted host. The Compozy CLI requires the short-lived approval token as a process argument. Never use this invocation test in a shared OS account. It is disabled on native or live profiles.

```bash
python3 planeo/platform/tools.py --root "$LAB" verify --exercise-fixtures
```

Expect six ready MCP services, ten profile roles with `3 native calls` and CTO exclusion. The real daemon handles the calls. No LLM is involved. Each fixture responds only for the exact ticket fixed by its launch binding. A cross-crew ticket, an extra target argument and an unknown write tool are all rejected. An approval-gated invocation without an operator grant was refused in the local rehearsal.

| Profile service | Single callable name | Input | Scope |
| --- | --- | --- | --- |
| `shared-search` | `search_evidence` | `{"ticket":"VOTE-18"}` | Approved knowledge facts |
| `shared-github` | `github_evidence` | Same | Synthetic repository and revision metadata |
| `shared-kubernetes` | `kubernetes_evidence` | Same | Workload summary only |

For Boutique use `SHOP-42`. An example normalized hosted tool ID is `mcp__shared_github__github_evidence`. This overlay gives the agents an explicit narrow hosted MCP allowlist. Their broader default native tool set is intentionally unavailable during this test. The operator can still use the session terminal. The original `deny-all` provider permission mode is unchanged. Native CLI operator calls and provider decisions are different trust paths.

## Revert and compare

```bash
python3 planeo/platform/tools.py --root "$LAB" remove
python3 "$PILOT/planeo/setup.py" --root "$LAB" verify
python3 "$PILOT/planeo/setup.py" --root "$LAB" stop
```

Keep the checkout and interpreter paths stable. Each profile sidecar uses the absolute fixture script path. The local `shared-tools.json` file stores originals with private permissions for reversal. Do not share it. An edit to a managed file stops restoration before changes are applied. Inspect manually rather than replacing an edited file. This experiment expects original PR 1 profiles. Never point it at your daily Compozy home.

## Enterprise endpoints

Use the [provider and authentication guide](PROVIDERS.md) for the separate native lab. Replace all six placeholders in [routes.example.json](routes.example.json) with partner-owned, approved HTTPS MCP endpoints in a private file outside Git. Use distinct endpoints with OAuth 2.1 PKCE, automatic client registration and `search.read`, `github.read` or `kubernetes.read` scopes respectively. Each endpoint must publish **one** read-only, non-destructive tool with the name above. The gateway handles actual authorization, context binding and credentials. General GitHub and Kubernetes MCP servers do not implement this narrow contract automatically.

```bash
python3 planeo/platform/tools.py --root "$NATIVE" install --routes "$HOME/.config/partner/mcp-routes.json"
for crew in demo-website demo-presentation; do
  for service in shared-search shared-github shared-kubernetes; do
    python3 "$PILOT/planeo/setup.py" --root "$NATIVE" cli mcp auth login "$service" --scope profile --profile "$crew"
  done
done
python3 planeo/platform/tools.py --root "$NATIVE" verify
```

Review each endpoint's issuer, requested grants and operator account. Do not grant scope escalations. Use hosted MCP for HTTP and OAuth. Verification checks the server, catalog, active role definitions and session diagnostic policy. It does not invoke remote tools. Sign out with `mcp auth logout` for each scope before removal.

Enforce repository allowlists with a read-only GitHub App installation. Limit Kubernetes to namespaced views of allowed deployments and service metadata. Exclude Secrets, exec, logs, port-forwarding and arbitrary namespace or API forwarding. Limit search to the authorized organization, repositories and approved observations. The crew identifier must come from the authenticated gateway. A shared profile on a single computer is a convenience layer, never an authorization boundary. Read-only hints, references and the operator's visible tool catalog alone do not prove policy enforcement.

## Recorded trial

On the pilot at `9ce8dace` the native fixture run passed 30 operator-mediated calls, 18 direct rejection cases per complete verification, plus the original PTY checks after reversal. Profiles included both existing Friday bridges. A targeted bootstrap evidence audit passed and the lab was stopped. The external role endpoints and paid provider calls remain untested. For real use require one signed invocation per route, verify input and output digests independently, and test tenant denial with an authorized synthetic identity. A profile cannot enforce that a provider's private shell commands pass through MCP.

See [Compozy MCP](https://compozy.com/docs/configuration/mcp-json), [agent policy](https://compozy.com/docs/configuration/agent-md), and [profiles](https://compozy.com/docs/profiles).
