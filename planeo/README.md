# Planeo in Friday Code

Use **Vote** to explain an image finding and **Boutique** to review a payment proposal. Both demos open in the same crew sidebar. Choose where the engineers run independently from how a local coding harness reaches a model.

[Enterprise setup](PROVIDERS.md) · [Remote agents and MCP](REMOTE.md) · [kind rehearsal](kind/README.md) · [Verification](checks/README.md) · [Two follow-up tasks](TASKS.md) · [Original 13 experiments](../experiments/planeo-friday/START-HERE.md)

## First five minutes

Use macOS or Linux, Node 22 or newer, Bash, npm and Git. Start in a disposable development account. Review the fork and its dependency alerts before introducing live credentials. This branch launches the local web edition of Friday. The release links in the upstream README install a different build.

```bash
git clone -b planeo/crew-enterprise git@github.com:ohanalabs-ai/every-day-friday-code.git
cd every-day-friday-code
bash planeo/run.sh install
bash planeo/run.sh check
bash planeo/run.sh preview
```

Open the private link printed in your terminal on that computer. Keep the terminal running. The link expires and works once. Ctrl+C stops the server. Restart a preview for a fresh temporary workspace. On macOS the installer prepares the locked arm64 or x64 PTY module. A local terminal self-test must pass. The install uses npm lockfiles with lifecycle scripts disabled. It still executes project and dependency code.

In **Crew → Teams**, select **demo-website → VOTE-18**. Switch between **VotePrincipal · claude** and **VoteDocker · codex**. Select **Human terminal**. Use `pwd` and `tty` to confirm the directory and terminal. Hide and resume. Toggle **Enterprise** to see AWS and Azure over the two harness icons. In a separate run use `bash planeo/run.sh preview Google` for Vertex AI.

![Local crew and cloud overlays](checks/local-crew.png)

**Preview agents are simulated. The human terminal is real.** It runs as the signed-in OS user. Its label identifies the agent and initial folder. The shell has its own login environment. It does not automatically assume the agent’s cloud identity or receive a pending command. Check the working directory, branch, principal and request before taking an authorized action. Commands and output are not automatically sent to the conversation. Shell history and shared files can persist. **End shell** terminates it. Resume is limited to the connected page. Restoring sessions after restart is still open.

A separate **Chat / Terminal** control restores Friday’s native Claude Code interface on eligible local coding threads. The human shell works with either harness. The native Codex conversation cannot be attached to a terminal through this switch. Remote agents have no local shell.

## Show the remote experience next

Stop the preview, then run `bash planeo/run.sh remote stub`. Repeat both tickets. The A2A panel replaces local crew chat. **Use sample evidence** fills a draft. The human presses **Send**. Expand **Trace** to compare the context, task and message across two requests. Try `/ask` for a human question or `/wait` followed by **Status** and **Cancel task**. The fixture exercises the wire protocol without a model or cluster.

![Remote Vote conversation](checks/a2a.png)

## Two configurations per demo

| Demo | Local roster | Remote roster | Expected handoff |
|---|---|---|---|
| demo-website · VOTE-18 | [Vote local](demos/demo-website/local.json) | [Vote A2A](demos/demo-website/remote.json) | VoteDE → VotePrincipal → Kubernetes and Docker → GitHub → Principal → human → DE. Explain V2. No repair. |
| demo-presentation · SHOP-42 | [Boutique local](demos/demo-presentation/local.json) | [Boutique A2A](demos/demo-presentation/remote.json) | ShopDE → ShopPrincipal → Kubernetes and Docker → GitHub → Principal → human → DE. Evaluate S2 and propose review criteria. No deployment. |

The local and remote configurations map the same five roles to harnesses or agent names. Each mode loads both demos. The organization seat **PlaneoCTO** receives only human-approved summaries. The remote pilot exposes ten crew engineers. It does not create an organization-wide cloud credential or publish CTO memory.

[friday-crew.json](friday-crew.json) defines 11 seats, three shared skills and six workflows. [layout.json](layout.json) binds teams, five rooms and project references. GitHub URLs provide context. They do not create isolated worktrees. `node planeo/build.mjs /absolute/path/to/desktop-user-experience` regenerates both from the approved role catalog. Review roster consistency after regeneration. The launcher uses Friday’s native bundle and room APIs and verifies the state after a server restart.

## Live local harnesses

Use the terminal where `claude` and `codex` already work. Use an approved test identity and a clean folder. Fresh pilots can start multiple real tool processes and incur usage. Stop previews first.

```bash
PILOT="$HOME/planeo-friday-pilot"
bash planeo/run.sh init "$PILOT"
bash planeo/run.sh start "$PILOT" local
```

Local mode uses normal CLI defaults. Choose **Main** or add personal accounts under **Settings → Coding tools**. For the separate enterprise environment follow [the provider guide](PROVIDERS.md). For later starts run `bash planeo/run.sh start "$PILOT"`. The enterprise switch stages the next mode. Restarting selects separate app data, crew records and runner state. Work in progress stays in its original pilot. Repeating `init` on an existing directory is refused.

## Rehearsal for a design partner

1. Have the DE restate the scope and identify the Principal. In **Automations**, inspect the three stages for that ticket. They start disabled, manual, with a daily limit of one and no automatic PR.
2. For a local live run, enable only the selected downstream steps 3 and 2 after review. Run **1 · Scope** manually. A manual run can start even with its switch off. Decline once in a disposable pilot to test the hold. Use a fresh pilot to test acceptance.
3. Trace both specialists, the join and the approval gate on the task graph. Inspect the evidence. Share only an approved brief with PlaneoCTO. Disable downstream steps afterwards.
4. Repeat with remote agents by sending approved text explicitly to each recipient. Show the task receipts. The remote bridge does not run Friday’s local workflow graph, move tickets in Jira, delegate automatically or share transcripts between agents.
5. Record the result in [results.csv](results.csv). Keep personal details, raw output and access links out of the record.

## Maintaining this fork

`origin` is the organization repository. `upstream` is the original project. GitHub’s fork-network setting is independent from Git remotes. The organization uses a detached repository. Target every feature and reconciliation PR at **`ohana/main`**. Reserve `main` for upstream tracking. Configure these remotes once in each new clone.

```bash
git remote add upstream https://github.com/splashxmoon/friday-code.git
git remote set-url --push upstream DISABLED
git config remote.pushDefault origin
git fetch --no-tags upstream main
git log --oneline --left-right HEAD...upstream/main
```

Evaluate upstream updates on a new integration branch. Re-run the verification suite before merging. The older scripts in [the archive](../experiments/planeo-friday/) intentionally fetch their original pinned upstream revisions. Use `planeo/run.sh` for this fork.


For the next isolated feature, branch from the maintained integration line. Replace the sample branch name for each task.

```bash
git fetch origin ohana/main
git switch -c planeo/rekorda-memory origin/ohana/main
git config branch.planeo/rekorda-memory.gh-merge-base ohana/main
```

For upstream changes, fetch `upstream/main`, create a separate reconciliation branch from `origin/ohana/main`, inspect the range, merge the reviewed upstream commit on that branch, rerun the checks and submit the PR against `ohana/main`. Never reset the integration branch to upstream.
