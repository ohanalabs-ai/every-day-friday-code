> **Archived upstream comparison.** The [active fork launcher](../../planeo/README.md) includes enterprise routing and the A2A experiments. The commands below reproduce earlier versions.

# Planeo Friday experiments

Start with the screenshots for a walkthrough, then use a separate pilot to verify each provider. Run the commands inside the extracted `planeo-friday` folder on Mac or Linux. Use Git, Bash, Node 22 or newer and npm. The ZIP includes the whole output directory and guides. Friday source and dependencies download separately.

**Start with [experiment 13](fork/README.md) for the terminal pilot.** Use `bash terminal.sh --install`, `bash terminal.sh --check`, then `bash terminal.sh --preview`. The preview simulates agent launches. The human shells are real. [See the crew with a terminal](fork/human-terminal.png).

**Which version should I open?** Use `profiles.sh` for the new fixed source revision with Bedrock file selection. The original `trial.sh`, [README](README.md), [findings](FINDINGS.md), [verification](verified.txt) and screenshots cover the v0.4.24 comparison. That older build lacks the picker. Keep their pilot directories separate.

## Choose the first test

| Experiment | Run or open | Pass condition |
|---|---|---|
| 1. No installation | [Roster](teams.png), [room](workspace.png), [automations](workflows.png) and [graph](graph.png) | Locate the two DEs, two Principals and the handoff in the payment graph. Screenshots show simulated harnesses. |
| 2. Original release control | `bash trial.sh --check` then `bash trial.sh` | The original 11 seats, five rooms, three skills and six workflows reload. Ctrl+C stops the preview. |
| 3. New source and profiles | `bash profiles.sh --install` then `bash profiles.sh --check` and `bash profiles.sh --preview` | Verify the same layout and the extra settings tests in [provider verification](providers/verified.txt). This preview simulates harnesses. |
| 4. Personal ChatGPT and Claude | Use [Accounts](ACCOUNTS.md) with `--empty` and `none` | Two ChatGPT accounts are distinguishable on fresh threads. Added Claude login routes to personal Anthropic. |
| 5. Bedrock | Prepare an empty pilot with your approved settings file. Check `--status` and start it with `--live`. | A synthetic request appears under the correct AWS identity and region. No manually pasted temporary token. |
| 6. Microsoft Foundry or Azure OpenAI | Choose the matching template in [Accounts](ACCOUNTS.md). Test CLI first, then a clean Friday thread. | Correct deployment and tenant recorded. Report a Friday login failure separately. |
| 7. VOTE-18 | Follow the seeded workflow rehearsal below. Decline first, then use a fresh pilot for acceptance. | No next stage on decline. On acceptance, two evidence reports converge into an explanation with no repair, branch or PR. |
| 8. SHOP-42 | In Automations inspect the Shop chain. Test a missing digest or checkout check. | Approval gates prevent release of unsupported work. Human gets only a proposal. |
| 9. CTO summary | Paste only a human-approved report into Org brief. Deliberately withhold the other. | PlaneoCTO identifies the missing evidence without inferring compliance. |
| 10. Local model and optional Google CLI | In a separate disposable pilot swap ShopDocker to a local Ollama model, then try Antigravity CLI on a fresh copy. See [model steps](README.md). | Compare identical input, missing facts, provider, fallback, latency and cost. No silent provider switch. |
| 11. Coding board and IDE | Use a synthetic Git repository. Select separate worktrees per editor. Add the crew members to a coding thread and inspect Tasks before starting the team. Compare against Chasm. | Record time to locate the correct agent and worktree. Verify ownership, manual hold, review and restoration individually. |
| 12. Paired computer and cloud access | Follow [UX-57](NODE.md). Try an approved Tailscale peer first. Test a cloud MCP client separately only with a scoped gateway. | Wrong-crew access, stale data, duplicate requests and revoked grants fail safely. No public shell. |
| 13. Patched crew terminals | Follow the [fork guide](fork/README.md). Compare the Principal and Docker shells in VOTE-18, then try a local Claude coding thread. | Separate paths and variables, explicit human control, same-page resume and clean exit. Verify a real Claude handoff separately. |

## Rehearse the two tickets

For experiment 13, replace `profiles.sh` with `terminal.sh` in the commands below. Choose one fresh crew pilot directory and initialize it only once.

```bash
# After --install and the single-user account checks. Use a clean OS account or VM.
bash profiles.sh --prepare "$HOME/planeo-crew-pilot" "$HOME/.claude/profiles/bedrock.json"
bash profiles.sh --status "$HOME/planeo-crew-pilot"
bash profiles.sh --live "$HOME/planeo-crew-pilot"
```

The first two commands seed and inspect records. The third starts the real, local app and may launch coding tools. Authenticate again when necessary. Existing Friday account registrations do not automatically appear in this separate state. Keep access at Plan. Do not attach a production folder, grant automatic approval or use Step away. The repository URLs are references. For an offline discussion use no project if the system requires a checkout. Confirm provider budgets and real credentials first.

1. In **Crew → Teams**, select the relevant desk. Use VoteDE or ShopDE to scope the goal. Check the repository room and named Principal.
2. In **Automations**, inspect the ticket's three graphs. Enable the matching **3 · Brief** and **2 · assessment** only for the chain under test. Run **1 · Scope** manually. A manual run can start even with the switch Off. The daily limit is one. A disabled downstream graph stops the chain.
3. Approve scope only if it is correct. Check the workspace board. Kubernetes and Docker can run in parallel. GitHub waits for both. The Principal checks the joined result. Authorize the text briefing only. Disable downstream graphs after testing.
4. Review the returned DE brief, then manually release the approved summary to the CTO. Use [the exact prompts](README.md) and fill in [results.csv](results.csv). No customer information, secrets or raw logs.

## What each file is for

- `friday-crew.json` defines the agents, skills and workflows. `layout.json` binds the three teams, room leads, repository references and workflows. The JSON import alone cannot restore all placements.
- `build.mjs` regenerates both JSON files from a separate checkout of Planeo’s shared agent catalog. Only run it to update the definition.
- `profiles.sh` provides the new source trial. `providers/` contains the profile initializer, native settings checks, second seed script, optional CLI probe and example files. [Accounts](ACCOUNTS.md) explains each.
- `trial.sh` and `trial.mjs` retain the original v0.4.24 experiment. `UI-GAPS.csv` contains all 57 Planeo backlog items, including computer enrollment. [Findings](FINDINGS.md) records the comparison criteria.

A preview proves layout and routing structure. A live pass requires the intended provider’s own usage evidence. Keep failed checks as open items.
