# Planeo in Alma Legion

[Open the 26 screenshots](GALLERY.md) · [Operator experiments](../labs/START-HERE.md) · [Provider setup](../labs/planeo/platform/PROVIDERS.md) · [kind and kagent](../labs/planeo/kind/README.md)

![Crew board, specialist terminal and distinguished engineer](screens/01-board.png)

Use **Alma for the desktop, Herdr Core for terminals, Sheepdog for the optional conversation**. This is an opt-in perspective in the Go / MyGo binary. It uses Alma's Legion and board types with separate pilot JSON. There is no new web desktop or dependency on Alma's normal server. Pilot changes do not appear on the normal Alma boards. The experiment does not depend on a Herdr App mod running in Alma. Those are different UI hosts.

## First launch on a trusted Mac or Linux workstation

1. Use a disposable user with Git, Bash, Go 1.27.5, Python 3.11–3.13 and Node 22+ on a trusted absolute PATH. Install the platform's native development tools (Xcode command line tools on macOS). Allow the Go dependency downloads. Linux x86-64 headless rendering and build were tested. Mac signing and installation still need verification.
2. Install [Herdr Core](https://herdr.dev/) 0.1.23. For a manual install select your OS and architecture from the [release manifest](https://releases.herdr.dev/core/0.1.23/manifest.json). Check the archive with `shasum -a 256` against its entry. Extract to a new user-owned directory outside your repository. Put `herdr-core` there, make a sibling link with `ln -s herdr-core hc` and add that directory to PATH. Check `hc --version`. Do not run unreviewed gallery installers.
3. From the extracted source root or a fresh checkout run the following. Leave PLANEO_PY unset for the first unsigned rehearsal.

```bash
git clone -b planeo/herdr-pilot https://github.com/ohanalabs-ai/alma.git alma-pilot
cd alma-pilot
bash planeo/start.sh
```

For an extracted ZIP skip the clone and enter its top directory. Add `--check` to build and validate without opening a window. Default state lives in `~/.planeo-alma`. For a second isolated rehearsal export a new short absolute `PLANEO_HOME` before launch. Pass `--root "$PLANEO_HOME"` before any lab subcommand when using this override. To open through the existing Legion page, launch a locally configured normal Alma using the same binary with `ALMA_PLANEO_HOME` set to the pilot root and `PLANEO_KIT` set to the absolute kit directory. Only use one pilot window at a time.

## Five-minute partner exercise

1. Select **Check workload readiness** in demo-website. Confirm the terminal changes to vote-k8s. Press **git status**, **Send**, then **Confirm**. A real command runs against a disposable worktree. The UI exposes the tail of an attributed terminal and single-line input. Use attach for interactive prompts and full scrollback.
2. Open Legion, then Work plan. Choose a method and run **Prepare review → Run fixture**. The Principal uses the shared roster and a loopback A2A stub. Expect eight events in the default Vote plan. Request evidence from Pull requests. This decision is local and never merges a PR.
3. Retain a note in Rekorda, promote it to the crew, ask “memory” and inspect OKF and Graph. Ask “who needs review” for current owners. The brief is deterministic and other questions return the release summary. Inspect the sample security gaps, migration inventory, change impact, receipt examples, route descriptions and MCP scope. The receipts view also includes archived traces. Check the current run on disk under `run-*/result`.
4. Switch to demo-presentation. Compare the two Boutique repositories. Expect five events in the default review. The crew uses the same five roles with separate state. Mission opens the Virtual CTO shell and organization summary. A crew change clears pending terminal input.
5. Close the window, launch again and verify the same shells and decisions. Herdr processes must remain alive for a live session. Reboot, crash and provider-session recovery are separate tests. `python3 planeo/lab.py check` verifies eleven named shell targets and sixteen worktrees, including the organization seat. `python3 planeo/lab.py stop` ends only tagged terminals including any attached child agents. Save work first. It retains files.

## Harness and signing options

The terminal fallback and the agent each have a channel. Generate the profiles before using --tools. The operator explicitly starts agents. Their own CLI handles authentication. For combined signing install Bun in addition to Node, then use a fresh directory and the pinned verifier setup.

```bash
bash planeo/kit/planeo/receipts/install.sh "$HOME/.planeo-signing"
export PLANEO_PY="$HOME/.planeo-signing/bin/python"
bash planeo/start.sh --check
python3 -B planeo/tools.py
python3 planeo/lab.py agent shop-de --tools
python3 planeo/lab.py agent shop-principal --tools
python3 planeo/lab.py attach shop-de --channel agent
```

Detach with Herdr's displayed shortcut. Use `--no-daemon` on versions of Codex supporting it if needed. Click **Agent** in the selected terminal. Use **Shell** to return to the human channel. Relaunch the pilot from the shell with PLANEO_PY set to verify new signed reviews. Each crew gets search, GitHub and Kubernetes fixture tools and a scoped review_ticket endpoint. The CTO receives none. Claude uses strict project settings. Codex receives config overrides. Inspect `tools/<crew>` under the pilot root. Keep other global tools disabled in this disposable account. Legacy enterprise account guidance is in the provider guide. Cloud identities are deliberately not inherited here. The scripts do not copy session tokens.

## Optional conversation and meetings

Install the matching [Sheepdog v0.2.34](https://github.com/kccarlos/herdr-sheepdog/releases/tag/v0.2.34) binary after verifying its checksum. In another terminal at the checkout, run `python3 planeo/lab.py voice` and select Voice → Open Sheepdog. Port 7777 watches this pilot Core with voice, brain and CLI off. For a separate scripted conversation run `python3 planeo/lab.py demo` and choose Scripted demo on 7778. Close with Ctrl+C. Neither command requires a paid key. Keep both on loopback.

For an approved disposable account only, stop the watcher, run `python3 planeo/lab.py voice-setup`, choose OpenAI and an entitled Live model, then run `python3 planeo/lab.py voice-live`. This uses Sheepdog's own setup and private voice.env. Review sheepdog.toml for loopback, hc, disabled web shell/files and data handling before continuing. Live voice may send pilot screen context to the provider. The daemon can observe both crews. Do not use secrets, real customer terminals or multiple tenants. ChatGPT subscription entitlement is separate. Exact model availability, costs, interruption and transcript retention need a live test. [Android can use the browser](https://sheepdog.top/docs/browser/#on-android). Test pairing and revocation on a separate test network.

For video, provision a consented short-lived Tavus conversation outside the pilot. Supply its HTTPS tavus.daily.co room through the app process environment, `PLANEO_TAVUS_VOTE_URL`, `PLANEO_TAVUS_SHOP_URL` or `PLANEO_TAVUS_ORG_URL`. Use an approved launcher, avoid shell history and unset it after use. The Video panel conditionally opens the external room in your browser. Browser history can retain room links. No automatic recording, calendar invitation, transcript upload, identity binding, model provisioning or Rekorda access is included.

## Evidence and limits

`python3 -B planeo/export.py --out "$HOME/planeo-observations-01"` writes reviewed notes only as indexed Markdown and parameterized Cypher plus events JSON. Bind params.json as parameters on a disposable Neo4j client. Never interpolate observation text into code. See the [example](verified/observations/index.md). No live Rekorda, Hindsight or Neo4j service backs these panes. The graph is illustrative. These are same-user data boundaries, neither a gVisor deployment nor an authorization system. Worktrees share Git objects. Shell commands run with your OS privileges. Do not use production credentials, repositories or clusters. Demo receipts verify recorded events against local pins. They do not prevent unrelated side effects or establish an external trust root.

Reproduce [native test results](verified/native.txt) from a fresh disposable root. The test executes git status, saves a note, records a review decision and runs both reviews. For the authenticated-service boundary see the [separate startup check](verified/onboarding.txt), which used unauthenticated installations and no model replies.

```bash
export PLANEO_TEST_HOME="$HOME/planeo-test-01"
export PLANEO_CAPTURE="$HOME/planeo-shots-01" PLANEO_KIT="$PWD/planeo/kit"
python3 planeo/lab.py --root "$PLANEO_TEST_HOME" init
(cd desktop-native && go test ./internal/app -count=1 -run '^TestPlaneo' -v)
python3 planeo/lab.py --root "$PLANEO_TEST_HOME" stop
```

For the signed test set PLANEO_PY first. See the [method study](../labs/planeo/methods/EVALUATION.md) before claiming any speed improvement. The kit includes the earlier Compozy test instructions and sources. Its base checkout steps are only for reproducing that separate baseline.
