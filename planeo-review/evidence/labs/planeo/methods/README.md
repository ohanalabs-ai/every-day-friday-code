# Choose the process and staff the review

**Run locally first.** A human gives the DE a goal. The workspace Principal splits it into evidence checks, chooses eligible specialists, and sends any unresolved needs back to the DE. A human decides whether to proceed. The same GitHub, Docker and Kubernetes definitions serve both crews. Access, tickets and history stay crew-specific. No new desktop. The existing CompozyOS method of invoking an MCP tool supplies the selector. [Results and sources](EVALUATION.md) explain why we keep a single reviewer for small work.

## 1. Run without models, credentials or a cluster

From this branch or the operator kit, use Python 3.11+ on macOS or Linux. Run these commands in a trusted shell. Keep your working directories private. Every output path must be new.

```bash
export KIT="$PWD"
export M="$KIT/planeo/methods"
umask 077
export RUNS="$(mktemp -d "$HOME/.planeo-runs.XXXXXXXX")"
cd "$M"
python3 test_methods.py -v
python3 run.py --request 'Check Dockerfile and CODEOWNERS' --crew demo-website --ticket VOTE-18
python3 run.py --job cases/vote.json
python3 run.py --job cases/shop.json
python3 run.py --job cases/small.json
python3 run.py --job cases/vote.json --method debate --out "$RUNS/debate"
```

Expect ten tests to pass. The request suggests Docker and GitHub in parallel. Vote schedules Kubernetes and Docker before GitHub, with Principal checkpoints. Boutique needs only Kubernetes and Docker. The small control uses a single Principal. The last command writes `events.jsonl` and `result.json` on a deterministic fixture. Inspect inputs, owners, dependencies, outputs and the final handoff. Parallel completion order can vary.

Try the next two negative controls separately. Both **should return status 2** with `blocked` and an inert draft. A gap never receives tools. The second simulates a poor review record. Removing a weak candidate must not give another agent authority by default.

```bash
python3 run.py --job cases/gap.json
python3 run.py --job cases/small.json --history cases/history.json
```

## 2. Review the proposed work before dispatch

`--request` only proposes tasks using explicit terms. Save and review the `suggestion` object as a job. Supply one need per task, a short sanitized brief and explicit predecessor IDs. Keep raw issue text, credentials and code out of remote tickets. The planner rejects missing dependencies, cycles and more than twelve tasks. Reduce large jobs to independent reviewable tickets. A complete plan is still a proposal.

For a real PR, use an approved clean local clone and check its full base and head against the human-approved PR. The example uses [the first pilot PR](https://github.com/ohanalabs-ai/compozy/pull/1). Ensure those commits are present. `change.py` consumes filenames only, emits counts and full revisions and never reads a repository itself. No path, code or Git hook is interpreted as a command. Compare the four uncovered areas with [the recorded result](evidence/pr1.json). Exit code 2 is expected.

```bash
export REPO=/absolute/path/to/approved/compozy
BASE=17aa7baef37351e54cc805fcf05edb14b3fbc230
HEAD_ID=9ce8dacebc8d075036b7603fde2b0fd172e94b23
git -C "$REPO" diff --no-ext-diff --no-textconv --name-only --no-renames -z "$BASE" "$HEAD_ID" -- |
  python3 change.py --base "$BASE" --head "$HEAD_ID" --crew demo-website --ticket PR-1
```

The parser reads the approved [roster](roster/index.md), checks its [log](roster/log.md) and requires an exact tag. A heuristic priority `(passed + 2)/(total + 3)` starts at two thirds. Below 0.60, on a tie or without a match, stop and ask the DE for review. This score is not a calibrated probability. Grant no powers to a proposed specialist. Define a narrow responsibility, acceptance fixture, failure test, tool contract, escalation rule and human owner. Review the definition, code allowlist, roster index and log in a new PR. Changing a Markdown tag alone cannot create a runtime seat.

For a new review cycle, a human can compile an externally reviewed ledger. Each JSON line requires `crew`, `ticket`, `owner` (approved role ID), `need` (approved tag), `passed` (boolean), `reviewer` (opaque lowercase ID) and `evidence_sha256` (64 lowercase hex). Use `python3 feedback.py < approved.jsonl > "$RUNS/history.json"` then `--history "$RUNS/history.json"`. Duplicate outcomes stop the import. The operator must validate evidence and signature first. The importer does not authenticate the reviewer. Never learn from unverified model scores. Keep ledger records outside the client package.

## 3. Select a method

These are real scheduler choices in `run.py --method` and the MCP schema. They are deliberately bounded. Every route ends at a human. No permission to merge, remediate, spend or deploy follows from the plan.

| Choice | Behavior |
| --- | --- |
| auto | One qualified area → single. Independent areas → parallel. Multiple owners with prerequisites → supervisor. Gaps stop all three. |
| single | One Principal reviews all tasks together as a baseline. |
| fixed | Include all approved specialists. Unneeded seats receive a scope check. |
| parallel | At most three simultaneous reviews per dependency stage, then join. |
| sequence | Serialize in dependency order. Forward only named parent evidence. |
| handoff | Also pass the immediately preceding result to the next reviewer. |
| supervisor | Principal checks each stage. Pass its checkpoint to subsequent workers. |
| network | One bounded exchange of other owners' evidence. No recursive recruiting. |
| debate | Each selected reviewer challenges once. Principal adjudicates and summarizes. |
| critique | Principal drafts, DE critiques and Principal revises once. |
| approval | Require operator `--confirm` before fixture dispatch. This flag is rehearsal consent, never proof of identity or a production approval. |
| router | Emit the Principal's deterministic owner decision before each serial call. |

`--transport fixture` is offline. `local` uses the [loopback model experiment](EVALUATION.md). The other transports below accept only VOTE-18 and SHOP-42. The local operator can supply private jobs so inspect the contents first. The MCP client cannot supply jobs. A model hint on a seat describes its intended provider. The local transport shares one model across calls.

## 4. Sign a run through the existing A2A bridge

The assembled handoff already contains the optional modules. For separate PR checkouts, copy only the corresponding reviewed `planeo/` subdirectories into the operator kit. Add [receipts](https://github.com/ohanalabs-ai/compozy/pull/3) for signing, [the original pilot](https://github.com/ohanalabs-ai/compozy/pull/1) for the desktop and [kind](https://github.com/ohanalabs-ai/compozy/pull/6) for the cluster. Use the included Friday input or its [pinned source](https://github.com/ohanalabs-ai/every-day-friday-code/tree/54ba4e53b105aaa6c2e779b401da2dee74666ac8). Use Python 3.11–3.13, Node 22+ and Bun 1.4. Review dependencies before installation.

```bash
export FRIDAY="$KIT/friday-input"
export R="$KIT/planeo/receipts"
bash "$R/install.sh" "$RUNS/deps"
export PY="$RUNS/deps/bin/python"
mkdir -m 700 "$RUNS/pins"
for name in vote shop; do
  "$PY" "$M/run.py" --job "$M/cases/$name.json" --transport stub --friday "$FRIDAY" \
    --out "$RUNS/$name" --sign combined --trust "$RUNS/pins/$name.json" || break
  "$PY" "$R/receipt.py" verify --bundle "$RUNS/$name/receipts" --trust "$RUNS/pins/$name.json" \
    --events "$RUNS/$name/events.jsonl" || break
done
```

Expect verified true, source compared true, and eight Vote and five Boutique events. Replace `combined` with `custody`, `openexecution` or `off` on fresh paths for controls. Custody signs each reported step. OpenExecution seals the ordered run at close. The bridge uses a new process per dispatch. Parent evidence is explicit. It does not assume durable conversation memory. Check the signed event log for authoritative reported data. `result.json` and the MCP summary are convenience views. Signing on one host does not protect against a dishonest producer or a compromised anchor. Enforce policy before the operation using the separate [gateway experiment](../receipts/README.md). Never equate signing with tool interception.

## 5. Reproduce in the native CompozyOS cockpit

After the [base build](../README.md), place `compozy` and `acpmock-driver` on PATH. Keep the variables from section 4. Use a **new** fixture root. This overlay requires clean profiles, no bridge and no other overlay. The optional flag grants exactly one scoped fixture invocation per Principal through the real operator CLI. Use on a trusted single-user host only. Compozy receives its short-lived approval token in process arguments. Omit the flag for discovery only.

```bash
export LAB="$RUNS/cockpit"
python3 "$KIT/planeo/setup.py" --root "$LAB" init --port 43915
"$PY" "$M/desktop.py" --root "$LAB" --friday "$FRIDAY" --exercise-fixtures
```

Open **http://127.0.0.1:43915/**. In the owning profile select the Principal and inspect the MCP entry. Check for `mcp__planeo_review__review_ticket` with the correct ticket and method enum. On both profiles the CLI exercised the tool on a seeded Principal session and independently verified 8 and 5 events. The fixture chat transcript is scripted. This CLI test does not show an LLM choosing the tool, a new graphical method picker or live kagent. Inspect `$LAB/runs/<crew>/<run>` and keep `$LAB/anchors` private. When finished use `python3 "$KIT/planeo/setup.py" --root "$LAB" stop`.

## 6. Keep the scheduler on the operator host

Run one isolated MCP process per authenticated connection, with a dedicated unprivileged identity per crew. For a local stdio test use the server command below. Connect via a trusted MCP client. Manual users can send the three JSON lines shown through stdin then EOF. Give the other instance `demo-presentation` and independent directories.

```bash
"$PY" -E -s "$M/remote.py" --crew demo-website --state "$RUNS/host-vote" \
  --trust-dir "$RUNS/anchors-vote" --transport stub --friday "$FRIDAY" <<'MCP'
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"pilot","version":"1"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"review_ticket","arguments":{"ticket":"VOTE-18","method":"auto"}}}
MCP
```

- **Public cluster.** Complete the [kind runbook](../kind/README.md) through `test` first. Keep `PLANEOLAB_STATE` set on the trusted host. Replace `--transport stub --friday "$FRIDAY"` with `--transport kind --confirm`. The host checks cluster ownership, forwards a fresh loopback port and calls kagent for each assigned role. Only fixture markers are sent. Never give a partner account access to Docker or kubeconfig. This path needs live desktop validation.
- **Private remote reasoning.** On an authorized operator host use `--transport gateway --confirm --friday "$FRIDAY" --routes /absolute/private/routes.json` only after reviewing gateway identity, policy, egress and spend limits. The [Friday contract](https://github.com/ohanalabs-ai/every-day-friday-code/blob/54ba4e53b105aaa6c2e779b401da2dee74666ac8/planeo/REMOTE.md) expects a crew entry with `origin` (approved HTTPS gateway), `namespace` and `bearerFile` (external short-lived token path). Use private 0600 files. The gateway must map the five targets, verify the audience and crew and authorize each request. It receives sanitized prompts and prior evidence. Non-completed results stop the run. Never publish unrestricted credentials or expose a cluster endpoint to users. No live private deployment was tested.
- **Installer boundary.** Distribute only `skills/planeo-request` and [CONNECT.md](CONNECT.md). Keep `planeo-staff`, cases, scores, role definitions and evaluator code on a private host. Use a reviewed forced SSH command fixed to the absolute server command for that crew. Disable arbitrary commands, PTY, forwarding and environment overrides. Set a clean fixed PATH, resource limits, request quotas and independent audit storage. No SSH service is installed by this pilot. On a hosted gateway use short-lived identities and user authorization on every request. Do not allow unrestricted remote use of `--confirm`. The server accepts only two scalar fields and returns a brief handoff, run ID and status. Summaries can leak model context. Review/redact responses and repository visibility before external use. Private hosting and a thin client alone cannot guarantee method secrecy.

For internal use copy the reviewed `skills/planeo-staff` directory under `.claude/skills/` or `.agents/skills/` in a trusted pilot project. Start a new Claude Code or Codex session and ask for a plan only. Have the human validate the exported JSON. No remote service, access token or cloud login is included.
