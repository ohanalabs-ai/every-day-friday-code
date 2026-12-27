# Verification record

Tested in a Linux x64 cloud workspace with Node 24.22.3 against the fork based on `3b8d0a61d467ec6c93443caea0f54c3dadb433f2`. Commands run from the repository root. These are targeted checks. The full upstream cross-platform suite and packaged Electron application were outside this run.

| Check | Observed result |
|---|---|
| `npm run typecheck` | Passed |
| `bash planeo/run.sh check` | 39 focused tests passed. Native PTY opened. Account selection, preserved hooks, route isolation, terminal behavior, MCP and A2A checks passed. |
| Seed and restart in the same check | 3 teams, 11 Plan seats, 5 rooms, 3 skills and 6 disabled manual workflows. No duplicate additions after restart. Read-only MCP roster lookup returned 11. |
| `node --import tsx planeo/checks/codex.mjs` | Codex CLI 0.172.0-alpha.2 app-server returned the configured model and provider for Bedrock Mantle, Bedrock Runtime, Google Vertex and Azure OpenAI. No model turns. |
| `python3 planeo/checks/browser.py` | Playwright with Chromium passed the real-shell and remote fixture flows. Requires the Python Playwright package plus Chromium. |
| Enterprise launcher | A synthetic profile and stand-in harness executables opened the seeded localhost app. The route view exposed the two provider labels without profile paths or token values. Switching staged the next mode without changing the running one. |
| MCP | Both local stdio and authenticated loopback HTTP exercised a fixture over A2A. Wrong-crew tools, missing bearer and browser-origin requests were rejected. |
| [kind structural check](../kind/README.md) | 30 resources passed against the published kagent v1.0.2 schemas. |
| Live kind / Substrate | Blocked before cluster creation. Managed rootless Docker reported missing systemd `Delegate=yes` with kind 0.30 and 0.33. No agents were deployed. |
| Real cloud identities | Pending. No real AWS, Azure, Google, Anthropic or ChatGPT account was used. No paid model call, authenticated Planeo gateway run or real Claude chat-to-terminal round trip was verified. |

[Local shells and overlays](local-crew.png) · [Vote A2A](a2a.png) · [Boutique A2A](boutique.png)

## Release gates

- Recheck [GitHub dependency alerts](https://github.com/ohanalabs-ai/every-day-friday-code/security/dependabot) before running with sensitive data. At the first branch push GitHub reported 22 alerts on the default branch, including 17 high severity. This work did not triage or remediate those alerts.
- On a Mac, verify the native PTY, login paths, both CLI identities, the Claude conversation switch and a disposable Git worktree. A separate folder is insufficient for security isolation.
- Confirm each live request using provider-side usage records. Verify expiry and rejected authorization. Confirm that deployment, tenant and role failures never silently fall back.
- Run the kind rehearsal on a compatible host. Test an authorized gateway, a denied crew, two turns, a timeout and cancellation. Reconcile task receipts against the model gateway. Keep rollout limited to synthetic work until these checks pass.
