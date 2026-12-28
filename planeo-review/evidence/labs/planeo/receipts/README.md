# Signed receipts for a Planeo crew

**Start with the Agent Custody gateway.** Require the grant and Cedar decision at the point where an MCP request can reach a tool. Add OpenExecution when a reviewer needs a signed, ordered statement covering several calls or systems. The gateway can enforce a denial. A certificate issued afterward cannot prevent an operation.

This opt-in experiment exercises the upstream packages in a disposable local process. It does not modify CompozyOS or require Planeo credentials. It does not automatically cover commands, model calls or A2A traffic that bypass these paths.

| Experiment | Evidence | Boundary |
| --- | --- | --- |
| `custody` | One signed DSSE receipt per reported event, signed Merkle heads and inclusion proofs, independently verified with the upstream Python verifier | The SDK labels the facts **claimed**. This is a producer's report. |
| `openexecution` | One SHA-256 chain of ordered events and a locally issued Ed25519 certificate at close, checked by the upstream offline verifier | A manual local chain. No individual signatures until close. No OpenExecution hosted certification or revocation lookup. |
| `combined` | Each event gets a Custody receipt. Each OpenExecution payload binds its receipt ID and receipt bundle digest. Both layers must verify. | Still claimed if the source was a file or SDK. Two signatures on the same host do not establish independent witnesses. |
| `gateway.py` | A one-hour signed grant filters five real MCP tools to one. Cedar permits `send` and denies `new`. The gateway observes two outcomes. Use `--seal` for an additional OpenExecution chain. | Authenticated lab principal and attested role, with the existing Friday bridge using fixture A2A replies. No live cloud, Kubernetes or production identity. |

## 1. Install once

From the repository root on Linux or macOS, use CPython 3.11–3.13, Node 22+ and Bun 1.4. The lab needs package downloads at installation. Run as a regular user. Choose a path under a trusted directory with no other writers. The temporary directory below is private and unique.

```bash
umask 077
export R="$PWD/planeo/receipts"
export LAB="$(mktemp -d "${TMPDIR:-/tmp}/planeo-evidence.XXXXXXXX")"
bash "$R/install.sh" "$LAB/deps"
export PY="$LAB/deps/bin/python"
mkdir -m 700 "$LAB/anchors"
"$PY" "$R/test_receipts.py" -v
```

Expect eleven passing tests. The installer creates a fresh virtual environment. It uses Python wheel hashes and a frozen Bun lock with lifecycle scripts disabled, then checks the two OpenExecution verifier sources against pinned SHA-256 values. The application checkout and global Python and Node packages are unchanged. Python and Bun may use their usual download caches.

## 2. Compare the same four reported events

```bash
for mode in custody openexecution combined; do
  "$PY" "$R/receipt.py" record --mode "$mode" --events "$R/events.jsonl" \
    --out "$LAB/$mode" --trust "$LAB/anchors/$mode.json" || break
  "$PY" "$R/receipt.py" verify --bundle "$LAB/$mode" \
    --trust "$LAB/anchors/$mode.json" --events "$R/events.jsonl" || break
done
```

Expected in every mode are `verified=true`, `count=4` and `source_compared=true`. Each line emitted during recording acknowledges an append. The receipt ID is null in OpenExecution-only mode. Successful process exit and a new external trust file indicate finalization. A partial directory after failure is not a valid export. Always choose fresh names when rerunning.

Compare a deliberately changed source. This test should exit nonzero with a source mismatch.

```bash
sed 's/"ready":true/"ready":false/' "$R/events.jsonl" > "$LAB/changed.jsonl"
"$PY" "$R/receipt.py" verify --bundle "$LAB/combined" \
  --trust "$LAB/anchors/combined.json" --events "$LAB/changed.jsonl"
```

Keep anchors with the verifier through a trusted channel. Each records the approved run identifier, mode, expected count and public key material. Trusting a fresh anchor supplied by the same untrusted party as a replacement bundle defeats this check. Omitting `--events` verifies the bundle alone. It cannot tell whether the external source changed.

## 3. Require a signed grant and a real gateway decision

Set `FRIDAY` to the absolute path of the trusted Friday lab. The `friday-input` folder from the original Planeo handoff works. Alternatively clone the [pinned Friday pilot](https://github.com/ohanalabs-ai/every-day-friday-code/tree/54ba4e53b105aaa6c2e779b401da2dee74666ac8/planeo). The command starts that checkout's Node bridge. Inspect it first. Use synthetic data only. The gateway captures full fixture messages, unlike the digest-only SDK experiment.

```bash
git clone --branch planeo/crew-enterprise https://github.com/ohanalabs-ai/every-day-friday-code.git "$LAB/friday"
git -C "$LAB/friday" switch --detach 54ba4e53b105aaa6c2e779b401da2dee74666ac8
export FRIDAY="$LAB/friday"
```

Run both crews through their own isolated gateways. The final command for each verifies the prior export offline, without executing the bridge.

```bash
for crew in demo-website demo-presentation; do
  "$PY" "$R/gateway.py" --crew "$crew" --friday "$FRIDAY" \
    --out "$LAB/$crew" --seal "$LAB/anchors/$crew.json" || break
  "$PY" "$R/gateway.py" --crew "$crew" --out "$LAB/$crew" \
    --check "$LAB/anchors/$crew.json" || break
done
```

VotePrincipal sees only `ask_VoteK8s` and ShopPrincipal sees only `ask_ShopK8s`. Both must get a ticket-specific response to `send`. Both must get a denial on `new`. The check verifies two signed log entries per crew, attested agent and principal labels, observed execution, the exact Cedar policy digest, and corresponding allow/deny decisions. The optional chain binds the full signed receipt bundle digest, key fingerprints, original input, result, timestamp and ticket. Omit `--seal` for the Agent Custody-only control. That control checks against the provisioned keys during the exercise. For later independent verification, retain trusted copies of the public keys separately.

If extending the Compozy pilot, use its profile's stdio server entry to launch `agent-custody gateway --config /absolute/private/gateway.json` in place of the direct bridge. See [gateway.py](gateway.py) for exactly how this lab constructs the temporary config, grant, key files, policy and upstream. The temporary issuer keys and grant disappear after each probe. Provision independent protected identities and an external signer for a persistent gateway. Disallow routes directly to the upstream and avoid sharing one broad grant among crews.

## 4. Attach the signer to a runner

For streaming execution use `record --events -`. Supply one JSON object per line, flush and wait for one acknowledgement before dispatching another privileged step. Close stdin, require zero exit and verify before accepting the run. For a Python runner in the same virtual environment, import [receipt.py](receipt.py) from its trusted location and use the same context manager.

```python
from receipt import Recorder

with Recorder("combined", out=output_path, trust=anchor_path) as recorder:
    for completed in reported_steps:
        recorder.append(completed)
```

Every event has a unique public `id`, a public `actor` and JSON `input` and `output`. Optional public fields are `tool` and `status`, defaulting to `crew.step` and `executed`. Report failures explicitly using `failed`, `error` or `denied`. `ok` maps to `executed`. All public labels must be printable and at most 160 characters. Metadata such as the commit SHA, crew, tool version, policy digest and authorization reference is covered by the full event digest. Raw inputs, outputs and additional fields stay outside the SDK evidence. Do not supply secrets. Predictable data can be guessed from a digest. Use valid RFC 8785 JSON without duplicate keys, non-finite numbers or integers outside the safe range.

For workflows that require enforcement, gate the tool call **before execution** in a separate trusted process. Stop on an unavailable policy service or signer. Apply idempotency on retries and reconcile signed receipts with independent service-side audit logs. Require human authorization for changes using an exact payload, immutable target revision, operation ID and expiry. A changed payload needs new approval. Keep the approval key separate from the actor.

## Evidence and remaining limits

Local checks used Node 24.22.3, Bun 1.4.0 and Python 3.12.14 on Linux. All three modes finalized and verified four events. The streaming mode returned four signed IDs. The test suite checked actor, tool, input, output, metadata and status substitution, wrong trust keys, deletion, reordering, log edits, invalid signatures, broken receipt references and interrupted runs. A Cedar wrapper executed a local read once and blocked a write before its body ran. The two gateway tests independently passed offline re-verification and rejected the wrong crew's chain anchor.

These experiments demonstrate **tamper evidence**. They cannot prove the honesty or completeness of a reporter, a real human's identity, the execution environment, clock accuracy, policy coverage of other paths, or an absence of changes during execution. Logs and ephemeral signing keys live under one local user. An abrupt machine failure can leave temporary files. Local deletion or wholesale replacement of both trust and evidence requires independent retention to detect. Use short-lived workload identities, independent key custody, out-of-process enforcement, network controls and independently witnessed logs before a partner production trial. Review the [upstream strict mode requirements](https://github.com/svayatta/agent-custody/blob/6663c2f874227ee6cecbb7a9fdd2798951df574e/packages/receipts/examples/34-strict-mode.ts). The Ed25519 signatures here are **classical**. This pilot makes no post-quantum or FIPS certification claim.

### Sources and complementary options

- [Agent Custody tutorials](https://agent-custody.dev/receipts/tutorials) and [0.21.4 Python verifier and integrations](https://github.com/svayatta/agent-custody/tree/6663c2f874227ee6cecbb7a9fdd2798951df574e/packages/python). Claude pre/post hooks cover reported calls. An agent delegation over A2A can bypass SDK tool callbacks. The gateway test covers the MCP side of the existing bridge.
- [OpenExecution chain v2](https://github.com/Open-Execution/openexecution-provenance-spec/blob/4bcb061b2eb916920cdf9e3c702916746537f7a9/spec/execution-chain.md), [hash chain](https://github.com/Open-Execution/openexecution-provenance-spec/blob/4bcb061b2eb916920cdf9e3c702916746537f7a9/spec/hash-chain.md) and [Python verifier](https://github.com/Open-Execution/openexecution-provenance-spec/tree/4bcb061b2eb916920cdf9e3c702916746537f7a9/sdk/python). The local issuer uses the manual chain profile, millisecond UTC, RFC 8785, SHA-256 and Ed25519. Validation uses the upstream simple-bundle verifier and additional local consistency checks.
- [in-toto](https://in-toto.io/) and [SLSA provenance](https://slsa.dev/spec/v1.2/provenance) are complementary for build materials and outputs. [Sigstore Cosign](https://docs.sigstore.dev/cosign/signing/signing_with_blobs/) can sign an exported evidence artifact under a CI identity. These are follow-up options and were not used to sign this local experiment.
