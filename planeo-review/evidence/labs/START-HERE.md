# Planeo operator kit for Marcello and Santosh

Start with [the native desktop](screenshots/01-both-crews.png) and [the eleven-capture walkthrough](COCKPIT.md). Use the two local crews, pick a process and check who received the work. Verify one signed handoff. End with the migration impact report and the human decision. **The demo uses synthetic inputs.** No Planeo environment or production login is required. This kit contains internal operator logic. For a partner who needs only the request interface use the separate Planeo-Remote-Skill archive after provisioning a restricted host.

## 1. Check your copy and run the offline controls

Extract to a short, private path on a trusted Linux or macOS workstation. Use Python 3.11–3.13, preferably 3.12. Open a terminal inside the extracted `Planeo-Labs` directory. Keep this shell for later steps. Never use a production account or the supplied production login examples for a demo.

```bash
umask 077
export KIT="$PWD" PILOT="$PWD" FRIDAY="$PWD/friday-input"
export RUNS="$(mktemp -d "$HOME/.planeo-demo.XXXXXXXX")"
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c SHA256SUMS > "$RUNS/files.log" && echo "Files match"
python3 planeo/methods/test_methods.py -v
python3 planeo/security/test_review.py -v
python3 planeo/methods/run.py --job planeo/methods/cases/vote.json
python3 planeo/methods/run.py --job planeo/methods/cases/shop.json --out "$RUNS/boutique"
python3 planeo/security/review.py --org example.invalid --crew vote --as-of 2026-12-10 > "$RUNS/review.json"
```

Expect 10 routing tests and two evidence tests. Vote needs two specialist reviews before GitHub can establish what the evidence supports. Boutique hires only Kubernetes and Docker. The Vote security result has 48 missing items, one observation, one stale input, one gap and one conflict. For a negative control run `python3 planeo/methods/run.py --job planeo/methods/cases/gap.json`. Expect a blocked draft and exit status 2. [The method guide](planeo/methods/README.md) includes the actual PR 1 diff test. [The evaluation](planeo/methods/EVALUATION.md) documents where the local model failed.

## 2. Build only the original desktop

Use Git and Go 1.27.5. Install approved build dependencies on a machine that can fetch Go modules and public source. If the fork is unavailable, the same base commit is from [Compozy upstream](https://github.com/compozy/compozy). No fork PR needs to merge first. The extracted kit supplies all experiment modules and the Friday input. Do not apply patches on top of this copy.

```bash
cd "$KIT"
export BASE=17aa7baef37351e54cc805fcf05edb14b3fbc230
export BIN="$RUNS/bin"
mkdir -m 700 "$BIN"
git clone --no-checkout https://github.com/ohanalabs-ai/compozy.git "$RUNS/src"
git -C "$RUNS/src" switch --detach "$BASE"
(cd "$RUNS/src" && test "$(git rev-parse HEAD)" = "$BASE" && \
  go build -o "$BIN/compozy" . && \
  go build -o "$BIN/acpmock-driver" ./internal/testutil/acpmock/cmd/acpmock-driver)
export PATH="$BIN:$PATH"
export LAB="$RUNS/crew"
python3 planeo/setup.py --root "$LAB" init --port 43911
python3 planeo/setup.py --root "$LAB" verify
```

Open **http://127.0.0.1:43911/** in the same workstation's browser. Select Sessions → VOTE-18 Principal → Terminal. Check `git status -sb`. Hide the terminal with the minus control, switch to the Boutique profile and compare SHOP-42. All profiles gives an overview. Use the owning profile for the terminal. This creates eleven real shells on synthetic repositories. The transcripts are scripted. No custom web app is involved.

## 3. Give each crew the same three tools

```bash
cd "$KIT"
python3 planeo/platform/tools.py --root "$LAB" install
python3 planeo/platform/tools.py --root "$LAB" verify
```

Expect six services and three references on each of ten seats. The organization CTO has no shared MCP grant. In an isolated, single-user **fixture** lab only, the optional exercise below explicitly approves 30 individual read-only fixture calls. Their short-lived grant tokens pass through CLI arguments. Check the [scope and removal guide](planeo/platform/README.md) first.

```bash
python3 planeo/platform/tools.py --root "$LAB" verify --exercise-fixtures
python3 planeo/platform/tools.py --root "$LAB" remove
python3 planeo/setup.py --root "$LAB" stop
```

Try a **separate** native pilot only with approved accounts. [Provider setup](planeo/platform/PROVIDERS.md) covers Claude Code and Codex direct, AWS Bedrock, Google Vertex, Azure OpenAI, local Ollama, Gemini and Antigravity guidance, and how Alohomora creates AWS session profiles, ADC and separate kubeconfigs. Twelve combinations passed config validation. Both ACP clients initialized. No live enterprise inference or login was verified. Never share refresh tokens, browser sessions, real cloud profiles or production kubeconfigs. The fixture pilot strips cloud variables. The native pilot can inherit them.

## 4. Pick a process, sign the result and stop at a human

Use Node 22+, Bun 1.4 and the Python version above. Review [the dependency pins and trust model](planeo/receipts/README.md). The installer downloads into a new private directory. In a new fixture root this explicitly approves two operator calls and verifies the returned runs. Skip `--exercise-fixtures` for discovery only.

```bash
cd "$KIT"
export R="$KIT/planeo/receipts" M="$KIT/planeo/methods"
bash "$R/install.sh" "$RUNS/deps"
export PY="$RUNS/deps/bin/python"
"$PY" "$R/test_receipts.py" -v
export SIGNED="$RUNS/signed"
python3 planeo/setup.py --root "$SIGNED" init --port 43915
"$PY" "$M/desktop.py" --root "$SIGNED" --friday "$FRIDAY" --exercise-fixtures
```

Expect 11 receipt tests. Open **http://127.0.0.1:43915/**. The Principals have `review_ticket` with a method enum. The actual CLI exercise should end with **8 verified events for VOTE-18** and **5 for SHOP-42**, both `awaiting_human`. The MCP bridge uses synthetic A2A replies. The operator trigger does not imply that a model made the choice. See [all twelve choices and the remote service](planeo/methods/README.md). To close this lab use `python3 planeo/setup.py --root "$SIGNED" stop`.

Verify the included evidence independently from the desktop, with the receipt interpreter. Example public pins travel in the same archive to make the exercise repeatable. In production deliver and retain them through a separate trusted channel.

```bash
for name in vote shop; do
  "$PY" "$R/receipt.py" verify --bundle "evidence/$name/receipts" \
    --trust "evidence/example-pins/$name.json" --events "evidence/$name/events.jsonl" || break
done
"$PY" "$R/receipt.py" verify --bundle evidence/migration-chain \
  --trust evidence/example-pins/migration.json --events evidence/migration/events.jsonl
```

Expect 8, 5 and 3 verified events. Use [the three controls and gateway commands](planeo/receipts/README.md) to compare custody-only, chain-only and combined modes on identical inputs, then run explicit allow and deny cases on the actual Agent Custody gateway. Use `FRIDAY="$KIT/friday-input"` instead of cloning. Use the gateway for policy decisions and the combined chain for cross-step review. These checks detect changes to recorded events. The SDK can miss activity outside its path. Classical receipt signatures and the post-quantum report signature have different scopes.

## 5. Select the next independent trial

| Trial | What to show | Boundary |
| --- | --- | --- |
| [Signed migration review](planeo/migration/README.md) | [Owner plan](evidence/migration/plan.md), [impact](evidence/migration/impact.json), signed report, immutable authorized Git revision and tamper checks | ML-DSA-65 verifies report integrity. The inventory is triage. Real Graphify and Red Hat Ripwire agreed on three synthetic callers. No compliance result. |
| [Public Kubernetes](planeo/kind/README.md) | On a disposable local Docker host run render → up → status → test. Try `call`, then the method guide's `kind` transport. | [105 rendered objects and 30 validated resources](evidence/public-kind-render.txt). The cloud daemon lacked cgroup delegation. Live pods, gVisor and remote A2A remain unverified. The older [private path](planeo/KIND.md) is optional and unnecessary here. |
| [Security](planeo/security/README.md) | [36 features across 13 alternatives](planeo/security/matrix.csv), [468 attributed cells](planeo/security/comparison.csv), [76 connectors](planeo/security/connectors.csv), [52 implementation tickets](planeo/security/backlog.csv) | Public sitemap of 190 pages. Competitor claims come from RoboShadow. Current tool reads local evidence. Real connectors, Rekorda/Neo4j projections and enforcement are planned. |
| [Partner request skill](planeo/methods/CONNECT.md) | Provision a restricted host and share the small client ZIP only. Select the enrolled crew and request a method from Claude Code or Codex. | Local MCP and fixture loopback were exercised. No hosted endpoint, SSH tenancy, voice, video, autonomous PR approvals or production access is bundled. |

For a quick independent signature check on this **synthetic** report use OpenSSL 3.5+ after comparing the fingerprint to an independently trusted copy. The verification command in the migration guide additionally validates companion files and expected revision.

```bash
shasum -a 256 evidence/example-pins/migration.pem
openssl pkeyutl -verify -pubin -inkey evidence/example-pins/migration.pem \
  -sigfile evidence/migration/report.sig -rawin -in evidence/migration/report.json
```

The recorded PEM SHA-256 is `8ea0c4cea41d5c2f0291bec31b9375ec3da99aa05b1b1a63fb701e6febb41de2`. Obtain a fresh key pin independently for every new review.

## Reproduce or isolate a branch

All seven PRs target `ohana/main`. The [commit list](patches/COMMITS) pins the files in this handoff. [1 cockpit](https://github.com/ohanalabs-ai/compozy/pull/1), [2 tools and models](https://github.com/ohanalabs-ai/compozy/pull/2), [3 receipts](https://github.com/ohanalabs-ai/compozy/pull/3), [4 migration](https://github.com/ohanalabs-ai/compozy/pull/4), [5 security](https://github.com/ohanalabs-ai/compozy/pull/5), [6 kind](https://github.com/ohanalabs-ai/compozy/pull/6), [7 methods](https://github.com/ohanalabs-ai/compozy/pull/7). They remain drafts pending repository checks. To inspect changes against a separate clean base run `git -C "$RUNS/src" apply --check "$KIT"/patches/*.patch`. Apply selected patches only in a dedicated experiment checkout. Each changes a distinct path. The original Friday adapter comes from `54ba4e53b105aaa6c2e779b401da2dee74666ac8`, with its license. The package excludes binaries, model weights, dependencies, real inventories and private keys. Keep test roots private. Stop their daemons and remove a disposable kind cluster only after retaining the evidence you need.
