# UX-57 · Enroll this computer as a node

**Priority P0 · Desktop and Gateway**  
The success case is a human in cloud Codex asking “What on my Mac needs my decision for SHOP-42?” and receiving the right crew, machine, responsible agent, evidence freshness and a safe path back to that exact workspace. The desktop can be closed while a healthy daemon is running. A sleeping Mac must be reported offline.

## Evidence and boundaries

| Path | What was established | Limit |
|---|---|---|
| Cloud Codex → Sheepdog | The operator connected their machine through Sheepdog. The configured connector answered one read-only status request from this cloud session. Zero agents were listed at that moment. The available operations were status, propose plan and read plan. | No proposal was sent. That response alone cannot establish which transport carried it or prove a job runs on the computer. |
| Local client → Friday | Friday’s own stdio MCP server advertised eight tools on the disposable profile. Its `list_teammates` call returned all 11 records. | This is a computer-wide, owner-capable interface. A list of teammates can include role text and activity. It is too broad to publish. |
| Friday → another computer | The source has system Tailscale discovery, pairing and SSH host support. | Reviewed in source. No tailnet pairing, host install, phone connection or cloud MCP connection was made. |
| Friday → phone | The phone service supports a separate encrypted relay. | This is a phone transport. It does not deliver the cloud MCP requirement. |

Sources include [Sheepdog assistant handoff](https://github.com/kccarlos/herdr-sheepdog/blob/fddaa1e76da85afba1d66c4b4c1e09b02eabbd92/docs/assistants.md), [Friday’s local shim](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/local/outside-mcp.ts#L8-L21), [external tool definitions](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/outside-agents.ts#L28-L122), [Tailscale discovery](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/local/tailnet.ts#L6-L19), [computer choices](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/client/ComputersSettings.tsx#L77-L99) and [phone relay](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/local/reach.ts#L7-L16).

## Try your existing tailnet first

On two approved computers, verify the chosen peer is online in the existing Tailscale client and that tailnet rules permit only the intended pairing and service. Use Friday’s standard live UI and **Settings → Devices → Add a computer**. The launcher relies on the installed Tailscale client. The preview deliberately omits device services.

- Choose **Help this computer** (the label includes the current machine name) to lend a peer’s tools to a session here. Prefer the pairing code or link with a trusted operator on the peer. Choose it under **Runs on** for a synthetic test. If the controlling computer sleeps, this arrangement pauses.
- Choose **Run on its own** for a separately provisioned Mac or Linux host that must continue while the laptop sleeps. Setup installs Friday remotely over SSH. Use only an approved disposable host. The host must stay awake. A moved crew has [one execution home](https://github.com/splashxmoon/friday-code/blob/3d90096f46ffc1ad0149d638ed8cbc4b4d1eb218/src/crew-home.ts#L36-L45).
- Record the machine name, harness identity, working directory, continuity after a disconnect, and whether removal denies new requests. Do not expose Friday’s web port, stdio shim, local token, SSH or terminal through a public tunnel. Tailscale supplies a private route where both parties have access. An external cloud assistant does not gain tailnet access from this pairing.

## First Planeo implementation

1. **Enroll** in Settings → Nodes. Show computer identity, owner, expiry, allowed organization, crew, repository IDs, approved worktree roots and allowed capabilities. Confirm the matching short code locally. Bind a revocable device identity to the logged-in user. Default to status only.
2. **Connect outward** from a local service to a Planeo gateway over an authenticated, encrypted channel with short-lived device credentials. Use existing Tailscale connectivity for private hops where supported. A node needs no public inbound port. The cloud assistant authenticates to a separate HTTPS MCP endpoint with a user-scoped grant.
3. **Publish minimal status**. Map opaque runtime IDs to a trusted enrollment record. Team names and room labels are mutable. Offer only `node_status` and `list_attention` first. Return authorized summaries with an observation time, crew, workspace, ticket, role, machine alias, state and pending decision. Exclude prompts, raw roles, terminal output, absolute paths, environment variables, secrets and sibling crews. Unknown mapping means deny.
4. **Propose next**. Add `propose_plan` and `read_plan` only after read isolation passes. The proposal carries an explicit repo revision, scope, requested capability, operator, cost ceiling, expiry and idempotency key. A local user sees the exact diff or action in the identified agent’s context. Approval binds to that request, attempt and revision. Recheck authorization at execution. Rejection, expiry or changed inputs stop it. A cloud caller cannot grant its own approval.
5. **Route execution** to an enrolled workstation or Planeo gVisor sandbox through a policy-aware adapter. Preserve the same IDs in the agent terminal, Jira, GitHub checks, signed audit events and scoped Rekorda evidence. Keep the local Friday credential on the device. Do not make an MCP proxy that simply forwards arbitrary Friday tool names. `start_session` begins immediately and defaults to Full. `answer`, `send_message` and `ask_teammate` can also initiate consequential work.
6. **Revoke** from either end. Stop accepting work, invalidate queued grants, end data streams, mark the node offline and require fresh pairing. Reconnection reconciles by event cursor and attempt ID so an old request cannot run twice.

## Release tests

| Exercise | Required observation |
|---|---|
| Cloud user entitled only to demo-website asks for both crews | Only authorized VOTE-18 fields return. SHOP-42 identifiers and counts stay hidden. |
| User renames a Friday team or supplies a different repository in a prompt | The server rejects scope expansion. |
| Human declines locally, or a cloud tool tries to answer its own proposal | No harness starts. A denial is recorded with actor, ticket and request ID. |
| Host sleeps, wakes and receives a retry | Stale status is visibly dated. There is one execution at most and no automatic move to a different host. |
| Node revoked while work is pending | Subsequent calls fail and previous links, session grants and queued approvals no longer work. |
| Review asks whether all crews satisfy a control | Only authorized summaries with evidence references, exceptions and missing owners reach the CTO. No claim of certification. |

UX-57 records a proposed feature. The trial provides a local read test, not the Planeo gateway, enrollment service or a deployed remote endpoint.
