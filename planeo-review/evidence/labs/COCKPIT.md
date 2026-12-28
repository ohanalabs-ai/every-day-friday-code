# Planeo crew pilot for Santosh

Open [the cockpit](screenshots/01-both-crews.png) first. It shows the actual CompozyOS web desktop on a local Linux daemon. The left rail contains both crews, the center shows specialist reports sent to the Vote Principal and the right pane is a live PTY in that session’s worktree. There is no custom frontend in this package.

## Run the demo

1. Follow [the build and startup guide](planeo/README.md) on macOS or Linux. Build the upstream Go binary and fixture driver in a fresh clone of [the PR branch](https://github.com/ohanalabs-ai/compozy/pull/1). The archive includes the six pilot files and a fallback patch against `17aa7baef37351e54cc805fcf05edb14b3fbc230`. Do not apply the patch if you already have the PR branch.
2. Keep the fixture daemon running. Select Sessions, Vote Principal and its terminal. Check `git status -sb`. Choose All profiles to show both crews. Switch to the owning profile for interactive work. Use − to hide a terminal. The × ends the shell.
3. Try the native provider configuration in a new root. Each crew has two Claude and three Codex seats. The CTO uses Codex. The native capture shows configured, idle seats. A successful sign-in and real turn require your approved providers.
4. For the [protocol and Kubernetes experiments](planeo/KIND.md), you can use the included `friday-input` folder instead of cloning Friday. Set `FRIDAY` to its absolute path and use the Compozy checkout as the working directory. It contains only the original transport, roster and kind dependencies from `54ba4e53b105aaa6c2e779b401da2dee74666ac8` with the original license. The infrastructure repository, secrets, runtime databases and binaries are excluded.
5. Read [the decision record and test boundaries](planeo/FINDINGS.md) before presenting results. The live cluster was blocked before creation by rootless Docker delegation. Rehearsal responses are scripted. No model-driven delegation, live cloud route, CVE assessment or human GitHub approval is claimed.

## Screenshot index

| Capture | What to check |
| --- | --- |
| [Both crews](screenshots/01-both-crews.png) | Session owner, ticket, branch and shell together |
| [Vote Principal](screenshots/02-vote-principal.png) | DE request and three specialist replies |
| [Boutique](screenshots/03-boutique-terminal.png) | Same workflow in a different profile |
| [Direct providers](screenshots/04-claude-codex.png) | Claude and Codex role assignments and the separate CTO |
| [Agents](screenshots/05-agent-catalog.png) | Five Vote roles alongside built-ins |
| [Board](screenshots/06-kanban.png) | Native status columns, project rows and child attention indicators |
| [Card drawer](screenshots/07-kanban-drawer.png) | Opening an idle DE thread from the board |
| [Profiles](screenshots/08-profiles.png) | Active profile and aggregate choice |
| [Project picker](screenshots/09-worktrees.png) | Multiple repositories and worktrees |
| [MCP](screenshots/10-mcp-pending.png) | Sidecar pending on the next message. Discovery logs are separate |
| [Cross-profile limitation](screenshots/11-cross-profile-error.png) | A terminal failed to authorize from the other profile. Switching to the owning profile worked |

The screenshots span separate rehearsals. Generated IDs and ports will vary. [Fixture](evidence/fixture-seats.txt) and [native](evidence/native-seats.txt) outputs use profile, agent, configured provider, board column, session ID and terminal ID. Also see [MCP discovery](evidence/mcp-discovery.txt) and [Helm and CRD checks](evidence/helm-and-kagent.txt). The code is pinned to [9ce8dace](https://github.com/ohanalabs-ai/compozy/commit/9ce8dacebc8d075036b7603fde2b0fd172e94b23).
