# Experiment 13 · A human terminal in the Planeo crew

**Recommendation for the pilot** — use the patch locally before maintaining a fork. The provider picker already exists upstream. Keep the terminal change separate so it can be reviewed or dropped independently. This kit starts Friday's local browser app. It does not modify an installed desktop app or publish anything to GitHub.

[Actual Linux screenshot](human-terminal.png) · [Verification](verified.txt) · [Source changes](planeo-terminal.patch) · [Account setup](../ACCOUNTS.md)

## Run it on your Mac

Open Warp or Terminal in the extracted `planeo-friday` directory. Use Git, Bash, Node 22+ and npm. Review the code and use a trusted, disposable account or VM. The install fetches the [pinned Friday source](https://github.com/splashxmoon/friday-code/tree/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc), applies the patch in its own cache and installs locked packages with lifecycle scripts disabled. On macOS the installer also prepares a pinned native terminal module for arm64 or x64. Use an interactive terminal for `--live` so Friday prints the private browser link.

```bash
bash terminal.sh --install
bash terminal.sh --check
bash terminal.sh --preview
```

Open the printed link on that computer. It expires and works once. Restart the preview to get another. Never send the link to a colleague. Each person runs their own copy. Preview simulates teammate starts. **The human terminal is a real shell with your OS permissions even in preview.** A private preview directory does not confine it.

1. Open **Crew → demo-website → VOTE-18 · docker-voting-app-example**. Pick **VotePrincipal · claude** and click **Human terminal**. Check the displayed starting path. Type `pwd`, `tty` and `role=principal`.
2. Choose **VoteDocker · codex**. Open its terminal. Type `pwd`, `tty` and `echo "${role-unset}"`. Expect a different agent folder, a different terminal and `unset` in a clean shell.
3. Switch back to VotePrincipal and **Resume terminal**. Type `echo "$role"`. Expect `principal`. Select **End shell** and confirm for both shells. Exit preview with Ctrl+C. Record the result under 13 in [results.csv](../results.csv).
4. In a live coding thread with an approved disposable checkout, compare `pwd`, `git rev-parse --show-toplevel` and `git status --short --branch` with the intended worktree before acting. If the label says **Agent folder · no active checkout**, there is no confirmed repository. A room's URL does not create a Git worktree. The label shows the start directory and will not track a subsequent `cd`.

## Test the existing Bedrock profile

Use the shell where your approved AWS login already works. Complete the provider checks in [Accounts](../ACCOUNTS.md). Use `terminal.sh` in place of `profiles.sh` throughout to stay on the patched build. Use a **new** destination for each initialization. Each live launch can use real accounts and incur charges.

```bash
bash terminal.sh --empty "$HOME/planeo-aws" "$HOME/.claude/profiles/bedrock.json"
bash terminal.sh --status "$HOME/planeo-aws"
bash terminal.sh --live "$HOME/planeo-aws"
```

Check **Main** and add personal Claude and Codex logins in this pilot as needed. Confirm the actual route against usage records. Restart with only `--live`. Once the accounts work, stop the empty pilot and seed a separate crew pilot. Sign in again for any added accounts. Confirm routing on each seat before enabling any workflow.

```bash
bash terminal.sh --prepare "$HOME/planeo-crew" "$HOME/.claude/profiles/bedrock.json"
bash terminal.sh --status "$HOME/planeo-crew"
bash terminal.sh --live "$HOME/planeo-crew"
```

Follow [the two rehearsals](../START-HERE.md#rehearse-the-two-tickets). Keep production access, public exposure and autonomous approvals off.

## Two controls, two jobs

| Control | Scope | What to verify |
|---|---|---|
| **Human terminal** | Local session owner in a Crew room or coding thread, including Claude and Codex seats | A separate shell for the selected agent. Manually review the request, account, folder and consequences. Only the human types and runs the command. Share a redacted result yourself if needed. |
| **Chat / Terminal** | Eligible local Claude Code driver in a regular coding thread | Restores Friday's own switch for continuing the conversation in the Claude CLI. Test on a fresh thread with an authorized login. Check the same conversation, profile and permission prompt after switching back. |

The [upstream switch](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/terminal-view.ts) was explicitly off. The [native screen adapter](https://github.com/splashxmoon/friday-code/blob/fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc/src/runner/screen-args.ts) supports Claude only. Friday cannot reliably tell when the Codex terminal is waiting on a person. The manual shell solves the immediate human handoff for both. It does not attach to Codex's conversation or inherit the selected agent's provider identity. Verify your shell's credentials separately.

The UI excludes remote, sandboxed and offline engine targets. It displays the agent's folder for a local seat with no engine. The app reuses its existing local terminal backend. This prototype adds no server-side access boundary, remote shell API, automatic forwarding of commands, approval override or durable audit trail. Shell output stays out of chat and the new panel skips saved browser scrollback. Normal shell history, local logs and shared filesystem access still apply. Do not enter secrets or assume that a request from an agent is authorized.

Hide and resume work within one connected page. Close shells deliberately. Persistence across restart, window close or network loss, per-agent worktree provisioning, audited human approvals and Planeo gVisor terminals remain follow-up work. Keep the local service private.

## Apply the patch to a GitHub fork later

Friday's [MIT license](UPSTREAM-LICENSE.txt) permits modification. Keep the notice when redistributing. No remote fork is required to try this. To develop independently, create the desired fork on GitHub, then run the following from the extracted kit, substituting its actual clone URL. Use a fresh checkout and an isolated build environment with no production credentials.

```bash
KIT="$PWD"
BASE=fd4db7ec8cfbd3da5743e8d03af4777f9cde31cc
git clone "https://github.com/YOUR-OWNER/friday-code.git" "$HOME/friday-planeo-dev"
cd "$HOME/friday-planeo-dev"
git fetch https://github.com/splashxmoon/friday-code.git "$BASE"
git switch -c planeo/human-terminals "$BASE"
git apply --check "$KIT/fork/planeo-terminal.patch"
git apply --index "$KIT/fork/planeo-terminal.patch"
git diff --cached --check
git diff --cached --stat
npm ci --ignore-scripts --no-audit --no-fund
npm run typecheck
node --import tsx --import ./test/css.mjs --test --test-force-exit \
  test/human-terminal.test.ts test/terminal-{tabs,line}.test.ts \
  test/screen-{record,words,commands,place}.test.ts
```

Review the staged diff before committing. This procedure stops before a commit or push. The kit launcher always checks the pinned cache against its own patch. Changes made to another checkout do not automatically appear in the kit. For macOS testing keep the launcher and native module check together. To compare against upstream, stop the patched app and use `bash profiles.sh --install` and `bash profiles.sh --preview`. They use a separate source cache.

**Release gate** — require a successful Mac PTY check, live provider usage for each intended identity, a live Claude switch and permission round trip, a real worktree check for both harnesses, and a security review before wider rollout.
