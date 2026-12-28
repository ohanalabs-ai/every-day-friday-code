# Planeo on CompozyOS

Start with the [native cockpit walkthrough](#walk-through-the-cockpit). [Findings and gaps](FINDINGS.md) records what actually worked. [The cluster runbook](KIND.md) uses the existing Planeo rehearsal. This folder adds only configuration, setup and verification commands. CompozyOS supplies every screen and terminal.

## First run on macOS or Linux

Use Git, Go 1.27.5 (see [go.mod](../go.mod)), Python 3.11+ and a short private path with no spaces. Use a trusted checkout and shell. Building downloads Go modules including Compozy's embedded web assets. The source build accepts local use without a Compozy account. Official releases have a separate sign-in flow.

```bash
git clone --branch planeo/crew-lab https://github.com/ohanalabs-ai/compozy.git
cd compozy
export BIN="$HOME/.local/planeo-compozy-bin"
mkdir -p -m 700 "$BIN"
go build -o "$BIN/compozy" .
go build -o "$BIN/acpmock-driver" ./internal/testutil/acpmock/cmd/acpmock-driver
export PATH="$BIN:$PATH"
export LAB="$HOME/.planeo-compozy-lab"
python3 planeo/setup.py --root "$LAB" init
```

Open **http://127.0.0.1:43817/** on that machine. The page comes from the original Go daemon. Keep it on loopback. No additional frontend, Electron build, API key, Docker or production repo is needed for this first pass.

`init` requires a new directory and a free port. A different rehearsal can use `init --port 43818` with a different root. Each root stores private local configuration, logs, synthetic repositories and a Compozy home in `runtime/`. The script completes onboarding for that home only. It invokes Git and starts real interactive shells under your user. Fixture mode uses a separate home, a reduced environment and the repository's own `acpmock-driver`. It is a local exercise without OS isolation. Use a disposable machine for untrusted inputs. Do not commit the lab directory.

## Walk through the cockpit

1. Select **All projects** and **Sessions**. The initial profile is `demo-website`. Expand `VOTE-18`. The left rail can pull a Principal up into **Needs you**. Select **VOTE-18 · PRINCIPAL**. Read the DE request, then the Kubernetes, Docker and GitHub replies in the middle.
2. Use **Terminal** in that session’s header. It opens the existing labeled shell beside the chat. Run `pwd`, `git status -sb` and `git worktree list`. Check that the current branch is `vote-principal`. Use **Hide terminal (−)** to preserve the shell. Close and reopen the browser and check the same terminal ID with `verify`.
3. Use the lower-left profile selector and **All profiles** to see Vote, Boutique and the CTO together. This is a browser-local overview. Switch to `demo-presentation` before opening its terminal. In **SHOP-42 · PRINCIPAL** review the checkout risk and the missing evidence. Open **Agents** to see that crew’s role cards.
4. In **Sessions → Kanban** inspect project rows, open a card and inspect its child indicators. The status board counts root threads. **Done** here can mean an idle session. No ticket approval, merge or real CVE finding follows from that column. In fixture mode the Principal may still have **Stopped before delivering** after the scripted replies. Inspect the replies and attention reason before acknowledging anything.
5. Select `planeo-org` to see the Virtual CTO. A human decides what summaries may cross crews. The example does not grant organization-wide memory access. Use a second lab in native mode for a live question. The fixture returns prewritten text.

| Profile | Primary workspace | Extra context | Seats |
| --- | --- | --- | --- |
| `planeo-org` | `planeo.dev` | Approved briefs only | Virtual CTO |
| `demo-website` | `docker-voting-app-example` | Vote monorepo | DE → Principal → Kubernetes, Docker, GitHub |
| `demo-presentation` | `demo-boutique-gitops` | `gcp-microservices-demo` as a second registered project and additional directory | Same five roles |

[crews.json](crews.json) defines each reusable capability once. The setup writes Compozy's required profile-scoped `AGENT.md` files under `$LAB/runtime/profiles/<profile>/agents/<alias>/`. All eleven sessions get separate worktrees of their **primary** repository and named PTYs. The additional Boutique directory is shared. Every demo repo contains only a placeholder README. The fixture uses native `--parent`, `--from-session` and `--in-reply-to` with actual session IDs. The setup schedules the messages and forwards the scripted answers. No model chooses the tasks.

## Operations

Run from the same checkout. Restore `BIN`, `PATH` and `LAB` in a new shell. Use the same binaries and paths for a given lab.

```bash
python3 planeo/setup.py --root "$LAB" verify
python3 planeo/setup.py --root "$LAB" cli workspace folder list --json
python3 planeo/setup.py --root "$LAB" cli session list --all --all-profiles --all-workspaces
python3 planeo/setup.py --root "$LAB" cli terminal list --workspace docker-voting-app-example --profile demo-website
```

`verify` checks the expected provider selection, project, branch, parent, worktree and running session-owned PTY for each original seat. It expects the seeded branch names. For a controlled shutdown and a later fresh set of shells, use the following commands. A daemon stop interrupts active work. Save work first.

```bash
python3 planeo/setup.py --root "$LAB" stop
python3 planeo/setup.py --root "$LAB" start
python3 planeo/setup.py --root "$LAB" reopen
python3 planeo/setup.py --root "$LAB" verify
```

`reopen` also works after an accidental ×. It keeps matching live PTYs and opens new ones for missing shells. Shell variables and running processes from exited PTYs are lost. If initialization failed partway, inspect the CLI error, stop that lab if it started and use a fresh path. There is no automatic deletion.

## Native Claude Code and Codex

Use a trusted development account with Node 22+, npm and approved provider adapters. Confirm your normal Claude Code and Codex sign-ins outside this lab. The built-in providers can start npm packages on first use. Review and pin the adapter commands under your enterprise policy before prompting. See [provider details and enterprise limitations](FINDINGS.md#identity-and-enterprise-routes).

```bash
export NATIVE="$HOME/.planeo-compozy-native"
python3 planeo/setup.py --root "$NATIVE" init --native --port 43818
python3 planeo/setup.py --root "$NATIVE" verify
python3 planeo/setup.py --root "$NATIVE" cli provider inspect claude --profile demo-website
python3 planeo/setup.py --root "$NATIVE" cli provider inspect codex --profile demo-website
```

Open **http://127.0.0.1:43818/**. Native mode retains the invoking user's home and environment so shared CLI logins may be used. It seeds sessions without sending prompts. Model usage can incur costs once you send a message. The seed sets `deny-all` for agent permission requests. Never assume that this confines arbitrary processes. No cloud keys, custom settings files or external repos are imported.

Try the following in Vote DE (Codex) and then Vote Principal (Claude), one at a time.

> VOTE-18. A workload is ready on vote:demo. There is no image digest, scan time, SBOM or build revision. Explain what can be concluded, split the missing checks between the specialists and give me the next human decision. Do not modify anything or contact external services.

Check provider identity and actual replies in both sessions. Live delegation is a separate test using [native session orchestration](https://compozy.com/docs/sessions/orchestration) or [Swarm](https://compozy.com/docs/extensions/swarm) with reviewed tool permissions. To add the existing remote tools use the [bridge instructions](KIND.md). Do not expose broad credentials through the session shell.

## Use this workstation as an MCP host

For a local MCP client, set the command to your trusted Python 3 executable and pass the following arguments separately. Use absolute paths for the setup script and lab root in client settings. The client must inherit a PATH containing the built binary. Stdio waits for an MCP client. The command exposes workspace operations including writes, so give access only to a trusted client.

```bash
python3 "$PWD/planeo/setup.py" --root "$LAB" cli mcp serve --transport stdio \
  --workspace docker-voting-app-example --profile demo-website
```

This exports the selected Compozy project. Importing remote kagent tools into a Principal goes the opposite direction and uses [KIND.md](KIND.md). Neither operation grants ChatGPT access to a laptop by default.

## Desktop shell and real projects

The tested path is the local web desktop. For the upstream Electron shell, use the same source revision and the repository's Bun version. Close other desktop instances. Keep the command below in a dedicated terminal. This source launch path is based on the [upstream desktop scripts](../desktop/package.json) and [demo target](../Makefile) and was not run in this lab. Use a disposable fixture root. The bundled runtime may restart the daemon.

```bash
bun install --frozen-lockfile
COMPOZY_HOME="$LAB/runtime" COMPOZY_UDS_PATH="$LAB/runtime/daemon.sock" \
  COMPOZY_HTTP_PORT=43817 bun run --cwd desktop dev
```

Use a separate native lab for real repos. Clone only authorized projects outside the lab. Select the intended profile, then **Add project**. Review project configuration, MCP approvals, Git hooks and worktree setup before starting sessions. For multi-root Boutique use a distinct workspace name and an approved second directory. Default to read-only source access. If both repos will change, give each its own managed worktree and session.

```bash
python3 planeo/setup.py --root "$NATIVE" cli workspace add "$HOME/src/demo-boutique-gitops" \
  --name boutique-real --add-dir "$HOME/src/gcp-microservices-demo" --profile demo-presentation
```

Create a fresh session with a crew role for the new workspace. The synthetic transcripts stay in their original projects.

## Fork maintenance

`origin` points to `ohanalabs-ai/compozy`. Use `upstream` for read-only comparisons with `compozy/compozy`. `ohana/main` is the integration base. Open separate PRs to that base for pilot work and reviewed upstream syncs. Do not force-update the base. These one-time commands assume the fresh clone above.

```bash
git remote add upstream https://github.com/compozy/compozy.git
git remote set-url --push upstream DISABLED
git fetch upstream main
git fetch origin ohana/main
git log --oneline origin/ohana/main..upstream/main
git config branch.planeo/crew-lab.gh-merge-base ohana/main
```
