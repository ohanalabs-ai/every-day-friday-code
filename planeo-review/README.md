# Planeo desktop decision lab

**Rehearse in Alma. Keep Compozy ready as the native fallback. Use Friday to show the delegation graph.** The decision is about which desktop tells a credible story to January design partners. No vote has been entered. All examples use synthetic tickets.

[Trial screenshots](evidence/README.md) · [Experiment and feature plan](PLAN.md) · [Herdr shortlist](HERDR.md) · [Scored catalog CSV](catalog/ranking.csv) · [Checks](evidence/verified/) · [Mobile interview](walkthrough/mobile-4.png)

[Launch the native Herdr rehearsal](herdr/README.md) · [Customer layout interview](studio/README.md) · [Archify intelligence](intelligence/README.md) · [966 layouts](catalog/all-layouts.csv) · [1,941 mods](catalog/all-mods.csv)

![Overview of the three trials](walkthrough/01-overview.png)

## Run the review without installing a desktop

In a fresh checkout of `planeo/decision-lab` enter `planeo-review`. For an extracted ZIP enter `Planeo-Review`. Use the directory containing this README.

```bash
export REVIEW="$PWD"
python3 -m http.server 43971 --bind 127.0.0.1 --directory "$REVIEW"
```

Open [the local interview](http://127.0.0.1:43971/) in your browser. Stop the server with Ctrl+C. No API, credentials, npm install or hosted data required. A standalone file is also supported. Build it with `python3 tools/standalone.py ../Planeo-Decision.html`. If your browser blocks local files or storage, use the loopback server above. Every screenshot is embedded in the standalone file. The original patches and lab code are in this folder.

1. Open **Screenshots**. Filter by desktop and capture type. Pick two images using Set left and Set right. Click a screenshot for full size. Use the arrow keys or Escape. The 108 unique captures include 26 Alma / Sheepdog, 48 Friday and 34 Compozy. The evidence folder preserves 18 duplicates and the index maps their aliases. Fourteen walkthrough captures document the selection app. The Layouts page has another seven native Herdr captures. Author previews are labeled separately.
2. Open **Feature matrix**. The proposed grades use the evidence boundaries beside each row. Grade 3 means locally tested within the described scope, 2 partial, 1 proposed or indirect and 0 no evidence here. The weighted percentage is an editorial starting point. The score does not measure speed, product quality in general, readiness for production or customer sentiment.
3. Select **Marcello** or **Santosh** in the top right. For each of 20 features pick a priority and rate all three experiences. Use ? for untested and Skip to exclude a feature. Include minutes, click counts and blockers in the notes. Save Herdr listings under the same reviewer.
4. On separate laptops use **Export ballot**. Import the other JSON on one laptop and confirm the named replacement. Only that reviewer's entry changes. Reopen Decision, compare required gaps and export the joint report. The two reviewers have equal weight. Required means a score below 2 from the person marking it required vetoes that candidate. An incomplete ballot or one with only skipped items cannot pick a winner. Equal rounded totals require a further trial.
5. Votes live in this browser origin only. The names are selectors without authentication. Export before changing ports, switching files or clearing storage. Keep ballots outside the repository. No network sync, server storage or automatic sending. The GitHub recipe links require Internet when explicitly opened.

## Review a customer workspace

- Open [Layouts](http://127.0.0.1:43971/#layouts). Ask which job matters, how much movement feels comfortable and how much information belongs on screen. Select one of ten candidates, nominate any other indexed layout and export the preference. Start each customer with **New interview**. No vote, consent or installation is implied.
- Open [Archify](http://127.0.0.1:43971/#architecture). Explain the native architecture, the Alma PR, change impact, a Compozy bug and the Vote release hold from the supporting artifacts. Each view links back to its evidence by file and digest.
- For real window switching use [the Herdr App instructions](herdr/README.md). A fresh-profile script creates two Principal shells and six synthetic status tabs. The native check retained all eight terminals through six layouts, a crew change and a window relaunch with Core still running. The browser cannot install mods. Alma does not load these Herdr App mods.
- Run `python3 tools/verify_review.py` for an offline consistency check. Compare the archive to a trusted digest before running code.

![Native Planeo status layout and switcher](herdr/screens/planeo.png)

## Rebuild a trial from the same evidence

Use private, new folders on a trusted disposable workstation. Use Git, Bash and Python 3.11–3.13. The helper only fetches an exact Git revision into a new folder and applies local files. It never runs gallery code, installs credentials or edits an existing checkout. Inspect changes before installing dependencies. Run this in a separate terminal from the decision server.

```bash
umask 077
export REVIEW="$PWD"
export TRIALS="$(mktemp -d "$HOME/.planeo-trials.XXXXXXXX")"
python3 tools/checkout.py alma "$TRIALS/alma"
python3 tools/checkout.py friday "$TRIALS/friday"
python3 tools/checkout.py compozy "$TRIALS/compozy"
```

Pass `--source /absolute/path/to/trusted-clone` for an existing local Git object source. Only the selected trial is needed. The patches are reconstructed in the new directories. This branch leaves each product runtime unchanged by default.

### Alma with Herdr

Install Go 1.27.5, Node 22+ and Herdr Core 0.1.23 as in [the Alma setup](evidence/alma/README.md). Alternatively start directly from [Alma PR 1](https://github.com/ohanalabs-ai/alma/pull/1). Use the separate startup check on a machine without a display.

```bash
cd "$TRIALS/alma"
bash planeo/start.sh --check
python3 -B planeo/tools.py
bash planeo/start.sh
```

Expect eleven named Core shells and sixteen worktrees. Select a board card, send git status, confirm it, switch to Work plan and run the Vote review. Repeat for Boutique. See [native test output](evidence/alma/verified/native.txt) and [CLI startup evidence](evidence/alma/verified/onboarding.txt). Optionally add Sheepdog on loopback and a consented pre-provisioned Tavus room as described in the Alma setup. No live media was established.

### Friday with both previous pilots

Use Node 22+ and npm. The helper combines [enterprise and terminals](https://github.com/ohanalabs-ai/every-day-friday-code/pull/1) and [cockpit lab](https://github.com/ohanalabs-ai/every-day-friday-code/pull/2) from the same base. These commands run in separate passes. Stop each server before starting the next.

```bash
cd "$TRIALS/friday"
npm ci --ignore-scripts --no-audit --no-fund
node --import tsx --import ./test/css.mjs --test --test-force-exit test/planeo-*.test.ts test/pr-panel.test.ts test/workflow-connections.test.ts
node --import tsx planeo/cockpit/run.mjs
```

Use the printed local address. Inspect execution, dependency joins, human review and evidence. For the optional Neo4j exercise, follow [the Friday guide](evidence/friday/README.md) in the rebuilt directory. For the human shell and route overlays, use `bash planeo/run.sh install`, `bash planeo/run.sh check` and `bash planeo/run.sh preview` there. Install replaces node_modules. Use a separate directory for normal Electron work. Keep the one-time local address private. [Provider choices](evidence/friday-pilot/ACCOUNTS.md) · [13 original trials](evidence/friday-pilot/START-HERE.md) · [32 focused test results](evidence/verified/friday-tests.txt).

### Compozy with its original screens

Use Go 1.27.5, Git, Python and a short private path. Build the original app and its fixture driver. Only use disposable projects.

```bash
cd "$TRIALS/compozy"
mkdir "$TRIALS/bin"
go build -o "$TRIALS/bin/compozy" .
go build -o "$TRIALS/bin/acpmock-driver" ./internal/testutil/acpmock/cmd/acpmock-driver
export PATH="$TRIALS/bin:$PATH" LAB="$TRIALS/compozy-profile"
python3 planeo/setup.py --root "$LAB" init --port 43911
python3 planeo/setup.py --root "$LAB" verify
```

Open [Compozy](http://127.0.0.1:43911/). In Sessions choose the owning profile before opening its terminal. The aggregate profile can show an authorization error. [Complete Compozy instructions and teardown](evidence/labs/START-HERE.md) · [Original findings](evidence/labs/planeo/FINDINGS.md). The archival findings describe earlier experiments. Use this decision guide for the updated comparison.

## Shared research across all three

Use the same two cases, tool scopes, routing methods, signing verifiers and kind configuration. Every copy includes the experiment code. The integration points differ by desktop. See [the test plan](PLAN.md) before interpreting a PASS.

```bash
cd "$REVIEW"
(cd evidence/labs && shasum -a 256 -c SHA256SUMS)
python3 tools/replay.py
python3 tools/test_profiles.py
```

With Node 22+, Bun and Python 3.11–3.13, enable the real signing libraries in a new virtual environment. Rebuild the Friday folder and install its Node dependencies first for the final command.

```bash
cd "$REVIEW"
bash evidence/labs/planeo/receipts/install.sh "$TRIALS/signing"
export PLANEO_PY="$TRIALS/signing/bin/python"
python3 tools/replay.py
python3 tools/test_profiles.py
python3 tools/profiles.py "$TRIALS/projects"
(cd "$TRIALS/friday" && node --import tsx "$REVIEW/tools/friday.mjs")
```

Expect 23 routing, defensive review and receipt tests with signing enabled, 24 A2A stub runs and two consent checks. The Friday probe uses the actual project approval code in a separate temporary HOME and state directory. It approves synthetic fixtures only. HTTP capability filtering is tested with an invalid placeholder origin. No server is contacted there. The script invokes allowed stdio services directly and verifies signed results. It does not run a paid chat turn.

In Friday select the generated `projects/demo-website` or `projects/demo-presentation` as the trusted project. Inspect .mcp.json and approve only the intended scope. The same file works with Claude Code. For Codex review codex.toml and use those tables in a fresh, isolated Codex config. Do not overwrite normal settings. The project directories contain the request skill. Ask for a review of VOTE-18 or SHOP-42 using auto. Reject a request for the other ticket. These project settings describe local fixtures and absolute host paths. Regenerate on each host. Alma also has a native profile generator and agent launcher. Compozy uses [per-seat grants](evidence/labs/planeo/platform/README.md).

For the optional Kubernetes transport follow the [public kind lab](evidence/labs/planeo/kind/README.md) from `$REVIEW/evidence/labs`. Complete its test on a machine with delegated cgroups. Then run `python3 "$REVIEW/tools/profiles.py" "$TRIALS/kind-projects" --kind-fixtures` with PLANEOLAB_STATE still set. Only the Principal uses the disposable kagent marker transport. The three evidence services stay local. [Client-only request skill](evidence/remote-skill/CONNECT.md) · [Direct, Bedrock, Vertex, Azure and local configuration](evidence/labs/planeo/platform/PROVIDERS.md). Never distribute an operator checkout or a live signing environment as a restricted client.

## Provenance and maintenance

- [Alma 2741853](https://github.com/ohanalabs-ai/alma/commit/2741853ef4884e2aa65b1557bb2a6cfcc9a09903), [Friday enterprise 54ba4e5](https://github.com/ohanalabs-ai/every-day-friday-code/commit/54ba4e53b105aaa6c2e779b401da2dee74666ac8), [Friday cockpit 69e901f](https://github.com/ohanalabs-ai/every-day-friday-code/commit/69e901fdc5fde6e24e65919952f8fb09679e901b) and [seven Compozy experiment revisions](evidence/labs/patches/COMMITS). Their licenses accompany the evidence. Keep third-party notices with redistributed source.
- [Herdr indexes and ranking](HERDR.md). Rebuild from snapshots with `python3 tools/index.py` and `python3 tools/screens.py`. The browser QA script needs Python Playwright and Chromium. Use `CHROME=/absolute/path/to/chromium python3 tools/test_ui.py`. It uses a disposable browser profile and binds an ephemeral loopback port.
- The shared copy includes reproducible experiment code, screenshots, sanitized results and failed boundaries. Private recordings, personal transcripts, session files, credentials, raw runtime data, unrelated projects, dependency trees and third-party binaries are excluded. The sample observations, archived signed records and routes are synthetic. Digest files check accidental change relative to a reviewed commit. Keep a separate trusted revision or anchor for a real audit.
