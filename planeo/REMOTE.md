# Remote crew transport

Use **A2A** for agent conversations and **MCP** for discoverable tools. A tool call and the Friday crew panel use the same A2A client. Run a separate MCP server per crew and human principal. Each server exposes five tools. A tool caller cannot supply a gateway, token, namespace or alternate crew.

```text
Friday crew panel  ── authenticated local API ─┐
                                              ├─ A2A 1.0 → scoped AgentGateway → kagent → Substrate
Claude / Codex IDE ── MCP tools/call ──────────┘
```

Both local and remote profiles are defined under [demos](demos/). The demo roster is allowlisted and names are checked against the local seats. A2A uses static configured bindings. Discovery, card signature validation and dynamic agent registration remain future work. The panel intentionally sends only reviewed text with a ticket and role. It never uploads a repo, terminal output or chat history. A2A responses are untrusted text. The bridge grants no write or execution authority. Enforce actual agent tools and egress at the gateway and worker.

![Boutique fixture](checks/boutique.png)

## Prove the protocol locally

```bash
bash planeo/run.sh remote stub
```

Open the one-time local URL. Choose **VOTE-18**, select VotePrincipal and use the sample evidence. A second message should have the same context and a new task. Send `/ask`, then answer. The same task should complete. Send `/wait` to exercise status and cancellation. Repeat in **SHOP-42**. The trace must show another context. These commands exist only on the fixture.

## Connect a real gateway

1. Copy [gateways.json](templates/gateways.json) outside the checkout. Use one HTTPS origin and one approved namespace for each crew. Enter the actual agent names in the corresponding roster if they differ. Never infer the tenant or issuer from the organization label.
2. Have an approved broker write each short-lived gateway bearer to a separate owner-only file. Use real scoped grants for this principal. Never expose a trusted-proxy controller directly, invent claims or use personal AWS credentials for another agent. Keep trust domains separate. Re-start on an identity or tenant change.
3. Launch the remote pilot explicitly. It loads the demo layout with local teammate launches simulated. The remote panel sends live requests on **Send**. Billing can apply. An unreachable agent produces an error without falling back to a local tool.

```bash
mkdir -p -m 700 "$HOME/.config/planeo"
install -m 600 planeo/templates/gateways.json "$HOME/.config/planeo/gateways.json"
# Edit origins, namespaces and bearer file references before starting.
bash planeo/run.sh remote "$HOME/.config/planeo/gateways.json"
```

## Offer the same agents as MCP tools

**Stdio** is the simplest choice for a local IDE. Use a unique name per crew. The examples register synthetic agents with the two CLIs. Run only the registrations you want. Review your CLI’s chosen scope before using a real gateway.

```bash
claude mcp add --transport stdio --scope local planeo-vote -- bash "$PWD/planeo/run.sh" mcp demo-website stub
codex mcp add planeo-boutique -- bash "$PWD/planeo/run.sh" mcp demo-presentation stub
```

Replace `stub` with the absolute path to the private gateway configuration to call the real crew. The MCP server reads only the selected crew’s token reference. To register in Friday, open its MCP connections, choose a local stdio server, use `bash` as the command and pass the absolute script path, `mcp`, the crew slug and the chosen configuration as four separate arguments. Assign only to the intended Principal. Do not expose the same tool back to the agent it addresses.

**MCP over HTTP** is available for native clients that need a URL. Run the following in an interactive terminal. Use separate ports and tokens per crew. Keep the local bearer distinct from every gateway credential.

```bash
umask 077
LOCAL_TOKEN="$(mktemp "$HOME/.planeo-mcp.XXXXXXXX")"
openssl rand -hex 32 > "$LOCAL_TOKEN"
printf 'Use this private local bearer file in the client: %s\n' "$LOCAL_TOKEN"
bash planeo/run.sh mcp demo-website stub 18951 "$LOCAL_TOKEN"
```

Use `http://127.0.0.1:18951/mcp` with the local bearer configured through the client’s protected credential mechanism. The other crew can use port 18952. The server accepts JSON POST requests and rejects browser origins. No SSE, public exposure, OAuth discovery or multi-user tenancy. A cloud-hosted IDE cannot reach a laptop’s loopback URL directly. Use a separately reviewed authenticated gateway for that case.

A tool call to `ask_VotePrincipal` can take the following arguments. The server returns text and structured content. Use the same conversation field for status, cancellation and follow-up.

```json
{"conversation":"vote-review-1","action":"send","text":"V2 omits the image digest. Explain only."}
```

| Action | Result |
|---|---|
| `send` | Starts or continues an agent context. An input-required reply resumes the pending task. |
| `new` | Starts another context after the previous task finishes. |
| `get` | Polls an outstanding task via `GetTask`. |
| `cancel` | Requests cancellation via `CancelTask`. Check the returned state. |

## What makes a reply trustworthy

- The URL is fixed to `/agents/<namespace>/<agent>/`. Use JSON-RPC `SendMessage`, header `A2A-Version: 1.0`, `ROLE_USER` and text parts. A previous kagent route can return HTTP 200 with an empty body. Empty responses, wrong JSON-RPC IDs, changed task or context IDs and completed tasks without evidence fail the check.
- Each request has a unique message ID. After uncertain delivery retry the identical message to reuse its ID. Do not assume a timed-out task stopped. Status and cancel work after a task ID was received. A synchronous request has a 60 second timeout.
- Results include ticket, agent, message ID, task ID, context ID, state and bounded text. A completed task indicates a protocol result. Independent evidence is required to claim model attribution, a change or a compliance result.
- State is in memory per process and conversation. The IDE and a separately launched MCP process have independent contexts. The panel retains up to 12 recent events per room and seat within the page. No durable ledger, resume after server restart, automatic delegation, audio, streaming or background polling is provided.
- For the optional platform exercise see [kind setup](kind/README.md). See also the [A2A specification](https://a2a-protocol.org/latest/specification/) and [MCP transport specification](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports).
