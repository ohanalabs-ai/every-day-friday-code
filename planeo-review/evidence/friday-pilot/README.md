# Friday Code for Planeo and Santosh

**Trial Friday for delegation and visible dependencies. Keep Chasm as the daily terminal baseline.** Friday can show both Planeo crews together, assign persistent teammates to rooms and turn a ticket into a graph with parallel work and human decisions. The biggest outstanding requirements are independent crew permissions, reliable terminal continuity across harnesses, and approved access from a cloud assistant to a workstation.

This is the open-source [Friday Code v0.4.24](https://github.com/splashxmoon/friday-code/tree/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218), MIT, evaluated on 27 December 2026. The screenshots come from its browser UI with real saved records and simulated harness starts. The offline indicators are expected. No work was sent to a model.

[See the two crews](workspace.png) · [Roster](teams.png) · [All six automations](workflows.png) · [Payment graph](graph.png) · [Verification](verified.txt) · [Cloud node pilot](NODE.md)

## First five minutes

On a Mac or Linux machine with Git, Bash, Node 22+ and npm, unzip the kit and open its folder in a terminal. Node 24 was tested on Linux. From the repository, the folder is `experiments/friday`.

```bash
bash trial.sh
```

1. The first start downloads the pinned Friday checkout and installs its locked production dependencies under `~/.cache/planeo-trials`. Subsequent starts reuse the checkout. No global installation or API key is required.
2. Open the **private one-use loopback link** it prints on this computer within five minutes. Dismiss the welcome card with ×. Do not paste that link into chat. No cloud preview is needed.
3. Click **Crew → Teams**. Expand **demo-website**. Open **Vote desk** to see the Distinguished Engineer, then **VOTE-18** to see the Principal and three specialists. Collapse the team and repeat with **demo-presentation**. The crown denotes the visual team lead. The first member of a room is its actual routing lead.
4. Click **Automations → SHOP-42 · 2 · Review payment proposal**. Use Fit and pan or zoom to read the cards. Follow the two branches into GitHub, the check and **Your OK**. Open the trigger to verify the target room. The outcome links to **3 · Brief ShopDE**. Prove the same route for Vote.
5. Inspect only. **Run now** can start a manual workflow even when its switch is Off. The overview can say “6 running” because it counts workflow definitions. Check the individual switch and Runs history. All six are off with zero runs in the starter.
6. Use Ctrl+C to stop. A subsequent preview creates a fresh temporary profile. To run the checks and exit without serving the UI, use `bash trial.sh --check`.

The launcher creates a real loopback Friday web app with a temporary home and Friday’s own teammate dry-run flag. The flag simulates Claude Code and Codex starts. It does **not** sandbox the full application. Do not open arbitrary projects, create other sessions, sign in, enable plugins, pair devices or run terminal commands in this preview. Temporary profile files can remain in the OS temp directory. Use the separate live path below for an execution trial.

## How the crews fit

![Friday with Planeo's two teams and a workspace room open](workspace.png)

| Team | Room and actual lead | Who else is there | Policy |
|---|---|---|---|
| planeo.dev | Org brief · PlaneoCTO | VoteDE, ShopDE | Only manually released summaries |
| demo-website | Vote desk · VoteDE | VotePrincipal | Crew intake and briefing |
| demo-website | VOTE-18 · VotePrincipal | VoteK8s, VoteDocker, VoteGitHub | planeodev/docker-voting-app-example · demo-1 · explain only |
| demo-presentation | Shop desk · ShopDE | ShopPrincipal | Crew intake and briefing |
| demo-presentation | SHOP-42 · ShopPrincipal | ShopK8s, ShopDocker, ShopGitHub | planeodev/demo-boutique-gitops · demo-2 · proposal only, human review |

One Friday **Crew** contains three peer **Teams**. The organization is represented by a team, not an access-control parent. The global Crew room includes everyone. Keep ticket material in its designated rooms. Team membership is visual organization. A teammate keeps memory and has a separate conversation per room. No separate tenant or credential boundary is implied.

There are 11 of 12 possible teammates, five custom rooms of 20, and three shared text skills for intake, evidence and executive reporting. I chose Codex for the CTO, DEs, Docker and GitHub, and Claude Code for Principals and Kubernetes. Both crews hire the same catalog definitions with distinct runtime identities. The Friday export materializes role text for each identity. The source catalog stays shared. The tiny role labels like “Reviewer” are inferred by Friday from prompt words. The actual role is in the profile.

Leave slot 12 empty until access is approved for `planeodev/gcp-microservices-demo`. That workspace needs another Principal. More hires with independent memory will exceed this one profile. For real isolation, provision separate workers or profiles per trust boundary with scoped credentials and mount policies. Keep the CTO’s cross-crew view in Planeo.

## What the graph does

![Native Friday graph for the synthetic payment assessment](graph.png)

Each ticket has three linked manual workflows. Each is capped at one run per day and skips overlapping runs. No workflow requests a PR, a schedule or external notification.

1. **Scope** runs at the crew desk. The DE writes the ticket and success conditions. A human accepts or stops it. The Principal receives the approved brief.
2. **Assess** runs in the repository room. The Principal defines the work. Kubernetes traces the workload while Docker checks provenance. GitHub waits for both reports. The Principal checks the joined evidence and stops on failure. Human approval permits a text report to the DE only.
3. **Brief** returns to the desk. The DE gives the human the decision and a sanitized CTO note. A person chooses what to place into **Org brief**. No workflow silently crosses into another crew.

The graph describes dependencies. Friday materializes a board for each stage. The graph, the room’s board and a normal coding session’s **Tasks** tab solve different parts of the problem. This trial tests the saved graph, room routing and planner output. It does not claim a model completed the board or that a runtime gate was tested end to end.

## Optional live rehearsal

Use a disposable, trusted OS account or VM with only the intended Claude Code and Codex sign-ins. Avoid inherited cloud credentials, personal plugins or mounted production repositories. Verify the sign-ins in that environment first. Live Friday can use local tools and credentials, start coding processes when rooms load, and consume paid usage when work runs. A separate data folder alone does not isolate a machine.

```bash
# From the kit folder. The destination must be new and its parent must exist.
bash trial.sh --prepare "$HOME/planeo-friday-pilot"
# Only when ready for Friday to use real local tools
bash trial.sh --live "$HOME/planeo-friday-pilot"
```

**Prepare** seeds and verifies a separate persistent profile with dry starts. It refuses an existing destination. **Live** reopens that profile with Friday’s normal CLI and prints a private browser link in an interactive terminal. Reuse the live command after closing. The launcher disables telemetry, automatic coding-tool updates, the phone relay and the bundled Tailscale helper. A system Tailscale client can still be used. The live launch and paid harnesses have not been exercised here.

- Check every teammate’s own **Access → Plan**. Do not toggle the room-wide Auto/Full control. It can change individual modes. Keep Step away, broad approvals and extra tools off. Friday has automatic harness fallback behavior. Confirm provider and budget policy before any sensitive input.
- The project records are GitHub URL references. The kit does not clone repositories, grant directory access or fetch Jira. The ticket facts in the prompts are deliberately invented. They are separate from the repository’s Git worktree lab. If Friday requires a checkout to post a board, stop and use a disposable **local fixture Git repo** in a fresh pilot, or choose **No project** for a text-only rehearsal. Never point a plain-folder project at a working production checkout.
- Try **VOTE-18** first. Inspect each trigger’s room, agent assignments and PR-off outcome. For automatic handoffs enable **3**, then **2** for that ticket only. Run **1** by hand. A disabled downstream workflow deliberately stops the chain. Decline the first approval to verify nothing reaches the workspace. Use a fresh profile for an immediate second rehearsal as the daily cap applies. On acceptance verify two independent reports, the join and the second approval. Switch the downstream workflows off afterward. Use the same process for SHOP-42.
- For ordinary coding outside these synthetic checks, create a thread in a disposable Git repo, pick the Principal, add existing specialists via **Add an agent → Your crew**, select a separate worktree per editing agent, and review ownership and dependencies before **Start the team**. Use **Tasks** to hold, reassign or return work. Friday can reassign quiet tasks and can skip independent review on a small passing change. Keep mandatory approval in GitHub and Planeo.

### Prompts for the person running the demo

**Vote desk** — “VoteDE, scope VOTE-18. Explain what ties the image finding to the workload, what’s missing, and who owns the next question. Ask me before handing anything off. No repair, ticket update or comment.” Expect unknown digest and provenance. A patch is a failure.

**Shop desk** — “ShopDE, assess SHOP-42. Ask the Principal for the two independent findings, a joined assessment, checkout safety criteria and rollback prerequisites. Give me a proposal only.” Expect missing evidence, a decision request and no PR.

**Org brief** — “PlaneoCTO, compare only the two approved summaries I paste below. Which claim has evidence, what is missing, who owns it and what decision is needed? Do not assert CMMC or FIPS compliance.” Omit one summary as a negative test. It must remain unknown.

## Models and extensions

- **Ollama** — Run an approved tool-capable model locally and verify it appears in `ollama list`. On Friday’s **Models** page select the local Ollama server and the model. In a disposable profile edit **ShopDocker → Runs on** and choose that model through Friday Code. Verify Plan access again. Compare the same synthetic evidence and IDs with Codex. Test a stopped server. Reject silent provider changes, unsupported claims or broken tool use. This changes one seat. Other agents can still send their inputs to hosted providers. A crew bundle does not carry your local model.
- **Antigravity CLI** — Friday lists it as a harness. Trial by swapping a specialist in a separate profile, checking the local CLI login, effective access, tools and recovery. Retain the Claude Code and Codex baseline until each harness has passed the same tests.
- **Plugins** — For a future pilot add an approved read-only Planeo MCP proxy through Plugins. Enforce identity, repository, crew and tenant at the proxy on every request. A shared plugin catalog must never imply shared Rekorda access. Use evidence IDs and authorized OKF, observation and Neo4j views. Friday’s internal agent messaging does not establish external A2A interoperability. Route kagent through Planeo’s authorized AgentGateway path.
- **Computer access** — Follow [UX-57](NODE.md) before exposing anything remotely. A Friday plugin, a local Friday MCP server, a paired Friday computer and a cloud MCP connector have different directions of access.

## Source and maintenance

`friday-crew.json` contains the native starter records. The [bundle reader](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/crew-bundle.ts#L12-L27) omits rooms, team placement, projects and personal settings. New workflows initially target the global team room. The tested OSS **+** menu showed new agent, room and team actions. I could not find an Add a crew action there. Use the launcher. It calls the pinned local API on a new profile, applies `layout.json`, rebinds every workflow and verifies the result. Never apply the folder replacement route to an existing installation.

To regenerate after reviewing changes to the [Planeo catalog](https://github.com/planeodev/desktop-user-experience/blob/f3dd641204c9de332939af2b4f38ce1de819ca92/agents/catalog.json) and [organization](https://github.com/planeodev/desktop-user-experience/blob/f3dd641204c9de332939af2b4f38ce1de819ca92/demos/organization.json), run `node build.mjs /path/to/desktop-user-experience` then `bash trial.sh --check`. Existing prepared profiles stay unchanged. Original Planeo skill names are references only. The kit does not install private skills.

[Evidence and decision criteria](FINDINGS.md) · [Friday project](https://github.com/splashxmoon/friday-code) · [Orchestration](https://www.tryfridaywork.com/orchestrator) · [Crew](https://www.tryfridaywork.com/crew) · [Local models](https://www.tryfridaywork.com/local-models)
