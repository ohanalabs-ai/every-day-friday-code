# Signed post-quantum migration review

Run this optional Planeo experiment on a private developer machine. It needs no Planeo credentials, cluster, model account or application server. After the preparation step the review runs locally.

A pinned Git snapshot goes through the [DrCintas quantum-safe inventory scanner](https://github.com/DrCintas/quantum-safe/blob/bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc/skills/quantum-safe/scripts/pqc_scan.py). The reviewer produces a candidate list, owner plan, change impact and event records. A fresh ML-DSA-65 key signs the report and the report binds each companion file by SHA-256. The private key stays in memory for the run. **Verification establishes evidence integrity relative to a trusted key.** Readiness of the application, actual deployed algorithms, human identity, audit completeness and FIPS module validation require separate evidence.

## 1. Prepare a private lab

From the Compozy checkout root, use a trusted recent Git and Python 3.12 on macOS or Linux. Choose a location outside every target repository. Use Python 3.12 through a native arm64 process on Apple silicon. The optional graph comparison supports Linux arm64 and x86-64-v3, and macOS arm64. Use the scan-only variant for an unsupported architecture.

```bash
umask 077
export MIGRATION="$PWD/planeo/migration"
export PQ_HOME="$(mktemp -d "$HOME/.planeo-review.XXXXXXXX")"
python3.12 -m venv "$PQ_HOME/env"
export PY="$PQ_HOME/env/bin/python"
"$PY" -m pip install --only-binary=:all: 'cryptography==50.0.0' 'graphifyy==0.9.136'
"$PY" -I "$MIGRATION/prepare.py" --out "$PQ_HOME/tools" --graph
```

Scan only by omitting `graphifyy==0.9.136` and every `--graph` flag. Use a new tools directory for a subsequent preparation. Python packages should come from your approved wheel mirror. The top-level versions are pinned. For a controlled rollout lock the resolved artifacts for your platform.

Preparation fetches the pinned scanner and, with `--graph`, one [Ripwire v0.7.3](https://github.com/redhat-et/ripwire/releases/tag/v0.7.3) archive. It checks embedded SHA-256 values for the scanner, archive and executable before writing them. [prepare.py](prepare.py) lists all pins. No installer, hooks, private credentials or target repository code are run. Use the same registered interpreter and trusted private tool directory throughout. The helper fetches executable tools directly from the publishers, so use only a trusted machine. For a disconnected evaluation stage the environment and tools in advance.

## 2. Run the local demo and tests

```bash
"$PY" -I "$MIGRATION/acceptance.py" --tools "$PQ_HOME/tools" --graph
"$PY" -I "$MIGRATION/review.py" demo --tools "$PQ_HOME/tools" --graph --out "$PQ_HOME/demo"
cat "$PQ_HOME/demo/plan.md"
"$PY" -m json.tool "$PQ_HOME/demo/impact.json"
```

The disposable project is a four-file Python example with two commits. The change sets an invoice signing label to `RS256`. No code in that project runs. The expected inventory is one new signature candidate at `signer.py` line 2. The owner is Identity. Confirm the actual signer and relying parties before planning a rollout. The test requires three upstream consumers in order of increasing distance.

| Consumer | File | Reason to retest |
| --- | --- | --- |
| `checkout` | `checkout.py` | Direct caller of `sign_invoice` |
| `submit_order` | `routes.py` | Application entry point |
| `test_submit` | `test_order.py` | Test covering the call path |

The demo exercises the real [Graphify CLI](https://github.com/Graphify-Labs/graphify/tree/422a14e288d63f53c623c2fa937d54a068842e7a) in code-only mode with `GRAPHIFY_BACKEND=none` and [Red Hat Emerging Technologies Ripwire](https://github.com/redhat-et/ripwire) via `--impact=sign_invoice --json`. Ripwire is the project matching the requested blast-radius description. Both binaries receive an isolated home and a minimal environment. Only the synthetic fixture is submitted to these two native parsers.

## 3. Verify the bytes

For the **freshly issued local demo only**, compare the SHA-256 of the public PEM to the fingerprint printed during issuance. Save the local pin before moving the bundle. For a received report, obtain the expected key or fingerprint independently through an authenticated channel. Copying a received key into a different directory cannot authenticate it.

```bash
shasum -a 256 "$PQ_HOME/demo/signer.pub"
cp "$PQ_HOME/demo/signer.pub" "$PQ_HOME/demo-trusted.pem"
export FIXTURE_SHA=4e6cf6fa2fa763ac8cd38db9e22a51a7630728a2
"$PY" -I "$MIGRATION/review.py" verify --bundle "$PQ_HOME/demo" \
  --trust "$PQ_HOME/demo-trusted.pem" --expected-commit "$FIXTURE_SHA"
```

The example SHA assumes the standard Git SHA-1 object format and the exact fixture shown above. An independent verifier with OpenSSL 3.5+ can also validate the report signature. The Python command additionally checks the companion digests and expected commit.

```bash
openssl pkeyutl -verify -pubin -inkey "$PQ_HOME/demo-trusted.pem" \
  -sigfile "$PQ_HOME/demo/report.sig" -rawin -in "$PQ_HOME/demo/report.json"
```

Expect `Signature Verified Successfully`. On macOS use the OpenSSL 3.5+ executable explicitly if the system command uses LibreSSL. The algorithm follows [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) through [PyCA cryptography](https://cryptography.io/en/latest/hazmat/primitives/asymmetric/mldsa/). The bundled public key itself is refused as a trust argument. An operator can still be fooled by a replacement trust file. Production verification needs a separately managed signer identity, approval policy, freshness, replay protection and an independent append-only record.

## 4. Review an authorized GitHub project

Use a clean, complete local clone of an approved GitHub repository. A full clone with `git clone --no-checkout` also works. Read the immutable full commit and base IDs from the reviewed change request, then require those objects locally. A local branch name alone cannot authenticate a revision. Check source provenance and branch policy independently. Never import another party's local Git configuration or pass untrusted scripts, tokens or environment variables into this lab.

```bash
export REPO="$HOME/src/my-approved-repo"
export HEAD_ID="$(git -C "$REPO" rev-parse HEAD)"
export BASE_ID="$(git -C "$REPO" rev-parse HEAD^)"
# Check both full IDs against the authorized change before proceeding.
"$PY" -I "$MIGRATION/review.py" scan --repo "$REPO" --commit "$HEAD_ID" \
  --base "$BASE_ID" --tools "$PQ_HOME/tools" --out "$PQ_HOME/change"
```

For a PR use the actual approved merge base. Omit `--base` for a single snapshot. Repeat step 3 for `change` using a new independent key pin and `--expected-commit "$HEAD_ID"`. Every run has a different signing key. Every output destination must be new.

| Artifact | How to use it |
| --- | --- |
| `report.json` | Exact commit and tree IDs, scanner identity and counts, skipped paths by type, candidate owner, path, rule and line. The optional candidate delta counts changes per path and rule. One deletion and one addition in the same bucket can cancel. |
| `impact.json` | Changed paths and reverse import reach through both Git revisions. Without a base there is no change set. Static analysis here covers Python imports rooted in the repository. Inspect other languages, deployment topology and dynamic dependencies separately. |
| `plan.md` | Owner review, migration pilots, compatibility and rollback gates. Prioritize actual data lifetime and exposure after confirming matches. |
| `events.jsonl` | Three digest and count events for downstream receipt experiments. The report authenticates them together. These are not individual execution signatures. |
| `signer.pub` and `report.sig` | Public key and detached ML-DSA-65 signature. Ignore extra files in a received directory. |

The scanner reads a temporary copy of ordinary Git blobs, without invoking target checkout filters, builds, tests or hooks. It ignores dirty working-tree edits and target `.pqcignore`. Skipped inputs include symlinks, submodules, Git LFS pointers, named secret files and files over 1,500,000 bytes. Test and vendor source are included where the scanner supports them. The scanner has additional language and directory filters. Caps per revision are 50,000 entries and 384 MiB of selected blobs. Over-budget snapshots fail and need a separately scoped review. Temporary content and reports may be sensitive. Keep them private. Use an isolated runner for untrusted inputs since parsing still consumes resources.

### Claude Code and Codex

The optional [review skill](skills/planeo-pq-review/SKILL.md) directs a reviewer to the approved CLI. In a trusted pilot workspace only, use either project skill path as appropriate. These commands refuse an existing directory. Never install a skill from an unreviewed target repository.

```bash
# Run once with the intended location. Claude Code uses .claude/skills.
export SKILLS_ROOT="$HOME/src/trusted-pilot/.agents/skills"
mkdir -p "$SKILLS_ROOT"
test ! -e "$SKILLS_ROOT/planeo-pq-review" && \
  cp -R "$MIGRATION/skills/planeo-pq-review" "$SKILLS_ROOT/planeo-pq-review"
```

Ask for `planeo-pq-review` with the approved interpreter, lab directory, target root and exact IDs. Request a review only. A human supplies the independently trusted verification key. The permission policy of the harness still applies. This experiment exercised the scanner and verifier directly. It did not grant a language model permission to modify code or run an autonomous migration.

## Measured locally

- Linux x86-64, Python 3.12, cryptography 50.0.0 and OpenSSL 3.5.7 verified a real ML-DSA-65 signature. The offline acceptance test rejected independent changes to all six files, a wrong public key, a wrong expected commit and the bundled trust path. It also verified dirty checkout handling, exclusions and scanner pin rejection.
- Graphify 0.9.136 produced 8 nodes and 13 links. The Ripwire 0.7.3 release archive contained a binary reporting `0.7.3-dev`. Both recovered all three expected calls. These are observed fixture paths, not evidence of complete coverage or speedup.
- On CompozyOS revision `17aa7baef37351e54cc805fcf05edb14b3fbc230` the scanner processed 21,804 files across 30,821 tree entries. It returned 496 candidate references, including tests. The local report signature verified. No vulnerability determination, exploit testing or compliance claim was made. No target contents, real inventory or production identifiers ship with this example.
- The [upstream MIT-licensed skill](https://github.com/DrCintas/quantum-safe/tree/bd93c57fecb2bd0a4181de4b7aac7b51099eb0bc/skills/quantum-safe) also discusses migration and TLS checks. Only its inventory scanner was used. No network probing, cloud changes or automatic rewrites are part of this experiment.
