# Planeo cockpit for Friday Code

**[Open the screenshot gallery](GALLERY.md)** · [Reproduce the original pilot](https://github.com/ohanalabs-ai/every-day-friday-code/pull/1) · [Friday MCP guide](../../docs/mcp-servers.md)

This opt-in local view helps a human follow work across a crew. Start with **Execution** to walk through a simulated handoff. Use **Friday activity** to see what this Friday profile actually reports. The two views have separate data sources. The pilot requires neither a paid model call nor a GitHub review request.

![Two parallel tasks in the Vote workflow](screens/execution.png)

## Launch on macOS or Linux

Use Node 22 or newer. Run from the repository root or the unpacked combined source folder. The combined ZIP already contains both pilots. To check out just the new lab in a fresh clone, use `git clone --branch planeo/cockpit-views https://github.com/ohanalabs-ai/every-day-friday-code.git`.

```bash
npm ci --ignore-scripts --no-audit --no-fund
node --import tsx planeo/cockpit/run.mjs --neo4j
```

Use the one-time link printed in the terminal within ten minutes. Keep it private. **Ctrl+C** stops the temporary Friday profile and database. The database option requires a local Docker engine with a Unix socket. Omit `--neo4j` to use the clearly labeled offline fixture.

This is Friday's local UI in a browser, served by the same local server used by the desktop edition. The lab uses a temporary home directory and strips inherited credentials from its Friday process. It has no preinstalled crew members. **Back to Friday** opens that empty profile. A temporary profile is not a sandbox. Treat any ordinary Friday terminal as a real shell.

### Open it inside Electron

In a dedicated source checkout, use a normal `npm ci` to install Electron and the native dependencies, then `npm run desktop`. In Friday open **Settings → Devices → This computer → Planeo cockpit → Open lab**. A browser using an authenticated Friday page can use `/?view=planeo` on the same origin. This path uses the current profile. The built-in graph uses fixtures unless the process was started by the Neo4j launcher. The Linux desktop bundle built without the optional embedded Tailscale helper because no Go compiler was available. System Tailscale was not tested. Browser checks used Chromium. macOS and packaged installers still need device testing.

### See the original crew and terminal overlays

The combined source ZIP or a checkout with [PR #1](https://github.com/ohanalabs-ai/every-day-friday-code/pull/1) includes the commands below. Keep this in a separate checkout from an Electron install because `install` replaces node_modules.

```bash
bash planeo/run.sh install
bash planeo/run.sh preview
# Stop with Ctrl+C before trying another mode.
bash planeo/run.sh preview Google
bash planeo/run.sh remote stub
```

In the default preview, open **Crew → VOTE-18**, enable **Enterprise**, and select VotePrincipal for Claude Code on AWS or VoteDocker for Codex on Azure. Open the attributed terminal and run `pwd`. **Preview Google** selects Google for both harnesses. **Remote stub** exercises A2A input, continuation and cancellation in a local protocol fixture. It has no human terminal. In a signed-in preview page, change the path to `/?view=planeo` and select **Friday activity** to see the native crew data. A preview can correctly say *Offline*, zero turns and unknown tokens. Provider icons identify selected configuration. They do not establish authentication, request routing or charges.

## Five-minute walkthrough

| View | Action | What to verify |
|---|---|---|
| Execution | Toggle cloud overlays, select VoteK8s and step forward. | Claude Code and Codex keep Friday's original marks. AWS, Google and Azure identify sample routes. This mixed three-route scenario is illustrative. PR #1 configures one default route per harness at a time. |
| Delegation | Follow VoteDE → VotePrincipal → VoteK8s and VoteDocker → VoteGitHub. | The tree shows responsibility. Friday's planner makes S5 depend on both S3 and S4. The Principal synthesizes and the DE hands off. |
| Task board | Select cards, advance and switch between crews. | The seven tasks and separate human checkpoint follow the replay. Each crew keeps its own position for this page session. |
| Human review | Select demo-presentation, play to the end and request review from `demo-reviewer`. Try `ShopPrincipal` first. | The roster name is rejected. Simulate acknowledgment or changes. Acknowledging never creates, approves or merges a real PR. VOTE-18 only allows a read-only explanation. SHOP-42 is proposal text only. |
| Friday activity | Open a profile with one folder named `demo-website` or `demo-presentation`. | Only members of the selected folder appear. State, queue length, turns and reported tokens refresh every 10 seconds. Unknown or ambiguous folders are empty. These are teammate totals. |
| CVE findings | Import [sample-trivy.json](sample-trivy.json) and filter by severity. | Four synthetic rows use public CVE identifiers for training. No scan was performed. A real Trivy JSON file stays in the browser view, limited to 5 MB and 1,000 CVE records. Leaving the view clears it. A report does not link a package to a running image without digest evidence. |
| Memory | Inspect Observations, download the OKF Markdown draft and select a graph node. | Trace, missing evidence and inference remain distinct. The draft is an example that needs approval. The graph shows source references. No production Rekorda request or Hindsight write occurs. |
| Customize views | Hide Memory or CVE findings and restore it. | Optional views are compiled into the app. View choices reset on reload. |

## What Friday supports

| Already present in Friday 0.4.25 | Added here |
|---|---|
| [Team board](../../src/client/TeamBoard.tsx), [workflow planner and approval gates](../../src/team-workflow-model.ts) | Separate Kanban and delegation views of a deterministic sample plan. The replay uses `workflowTasks`. It does not schedule work or mutate a live board. |
| [Pull request flow](../../src/client/PrFlow.tsx) and [forge actions](../../src/runner/pr-panel.ts) | Shared reviewer input, with a local-only callback for the lab. In a real PR the steering user opens **Pull request → Review → Request review**, enters an eligible username and clicks **Ask**. This sends a real request. The lab checks names only and cannot authenticate humans or enforce branch protection. |
| [Project memory](../../src/brain.ts), [teammate memory](../../src/teammates.ts), [MCP access levels](../../src/mate-apps.ts) and harness skills | Workload examples, scoped graph reads and a draft export. No claim of production tenant isolation, cross-agent retention, OKF conformance or savings. |
| [Claude settings](../../src/runner/claude-settings.ts), local crew folders and teammate usage | Icon next to selected Claude settings, local profile activity panel, and graphical overlays on the earlier pilot's crew and terminal badges. Remote machines and nondefault accounts do not inherit a guessed route. |

### Adding a panel

I found no supported runtime loader for third-party desktop panels in this version. MCP connections expose tools to agents. A harness plugin cannot register an arbitrary React view through those connections.

1. Add a typed component receiving `Lab` in [src/client/cockpit](../../src/client/cockpit). Register its ID, icon, title and component in [Cockpit.tsx](../../src/client/cockpit/Cockpit.tsx). Set `optional: true` for the visibility control.
2. Use an existing local API for reads. A new server route must check the authenticated local origin, constrain its input and return only the fields needed. Keep credentials and privileged actions on the server. The new [graph adapter](../../src/cockpit/graph.ts) only reads a fixed sample dataset. The browser cannot send Cypher or choose a URL.
3. Add tests and rebuild the desktop. No user-provided code, plugin manifest or third-party script runs at runtime.

### Evidence boundaries and follow-up

The launcher starts a disposable Neo4j Community 5.26 container pinned by digest and publishes only the HTTP port on loopback. It generates a temporary password and seeds two distinct `planeo.dev/crew/ticket` scopes. Each has five nodes and four relationships. The app rejects missing, out-of-order or cross-scope rows. An unavailable live database displays an error. It never silently falls back to a sample after a live failure. The Vote graph represents sample data flow. The Boutique graph represents a proposal review. The app source repo remains pending. Neither graph was extracted from a real commit.

Before production use, resolve crew grants through the Rekorda proxy, bind to allowed repo revisions and evidence IDs, honor denied and missing scopes, and require explicit human promotion of OKF records. The earlier PL-14 memory benchmark and PL-15 multi-repository Graphify experiment remain separate. For live delegation, map run, room, task, parent and trace IDs from the execution service. For real approvals, rely on verified forge identities and protected branch rules. A UI acknowledgment is never a deployment grant.

## Reproduce the checks

```bash
npm run typecheck
node --import tsx --import ./test/css.mjs --test --test-force-exit test/planeo-cockpit.test.ts test/pr-panel.test.ts test/workflow-connections.test.ts
node --import tsx planeo/cockpit/run.mjs --neo4j --verify-graph
node --import tsx scripts/build-local-desktop.mts
# Optional screenshot tests require Python Playwright and Chromium.
python3 planeo/cockpit/browser.py --neo4j
python3 planeo/cockpit/browser.py
# Only in the combined checkout after bash planeo/run.sh install
python3 planeo/cockpit/pilot.py
```

The screenshot tests start isolated local profiles. The first writes `screens/` and the offline test writes `screens-offline/`. The integration test starts real local PTYs and sends only a seat label and `pwd`. Review screenshots for local paths before publishing. Use feature branches based on `ohana/main`. Keep upstream imports separate.
