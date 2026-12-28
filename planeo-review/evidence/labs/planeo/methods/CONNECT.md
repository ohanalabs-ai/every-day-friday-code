# Request a Planeo review from Claude Code or Codex

This client contains a single instruction skill. It requires an operator-provisioned MCP service and a dedicated SSH identity with a forced command on the host. It has no standalone model or server. For a local rehearsal use the operator kit instead. Do not distribute the operator kit to a partner who should see only this interface.

1. Ask the operator for the exact crew, enrolled ticket, host key fingerprint, SSH user and connection alias. Use a distinct identity for each crew. Confirm the fingerprint through an independent trusted channel before connecting. Configure a trusted SSH host alias named `planeo-vote` with `IdentitiesOnly yes`, `StrictHostKeyChecking yes`, `ClearAllForwardings yes`, `ForwardAgent no` and your dedicated identity. Store no secrets in the project. Never grant a shell or forwarding access to the partner. Allow only the forced server command. Replace the alias with `planeo-boutique` for the other crew.
2. From the directory containing `planeo-request`, choose one command set in a **new trusted pilot project**. Copy only the reviewed skill. If using the developer kit first enter `planeo/methods/skills`.

```bash
export PROJECT="$HOME/planeo-client-demo"
mkdir -p "$PROJECT/.claude/skills" "$PROJECT/.agents/skills"
test ! -e "$PROJECT/.claude/skills/planeo-request" && cp -R planeo-request "$PROJECT/.claude/skills/"
test ! -e "$PROJECT/.agents/skills/planeo-request" && cp -R planeo-request "$PROJECT/.agents/skills/"
cd "$PROJECT"
```

3. Add a project-scoped MCP server. For Claude Code merge the following entry into the trusted project's `.mcp.json`. For Compozy use the owning profile's `mcp.json` and reference it in the Principal agent definition. Never replace other entries.

```json
{"mcpServers":{"planeo-review":{"command":"/usr/bin/ssh","args":["-T","-o","BatchMode=yes","-o","StrictHostKeyChecking=yes","-o","ClearAllForwardings=yes","-o","ForwardAgent=no","planeo-vote"]}}}
```

For Codex use the following entry in a trusted project's `.codex/config.toml`. Confirm your client supports project-local configuration and that the project is trusted. Review any trust request.

```toml
[mcp_servers.planeo-review]
command = "/usr/bin/ssh"
args = ["-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes", "-o", "ClearAllForwardings=yes", "-o", "ForwardAgent=no", "planeo-vote"]
tool_timeout_sec = 300
```

4. Start a new session in the project. Review the tool listing. Only `review_ticket` should be present on this server. Expect a single ticket in its schema. Use `$planeo-request` in Codex or `/planeo-request` in Claude Code and request “Review VOTE-18 with auto. Report the run ID and missing evidence.” For Boutique use the other connection and SHOP-42. Do not attach repository data or tokens. Leave client approval enabled.
5. Expect an enrolled ticket, run ID, transport, summary, `awaiting_human` and signing flag. A fixture or marker proves connectivity only. Ask the operator to verify the receipt against retained evidence. A missing service or failed request is a stop. Never substitute another crew's server. Disconnect by removing just the pilot configuration and have the operator revoke the dedicated SSH identity.

The interface supports only the two synthetic tickets. No hosted service is provisioned by this package. The SSH recipe is an operator integration path. The local MCP and A2A fixture path was tested. Treat the returned text as untrusted. The service retains evidence on its host. Voice, meeting access, organizational memory, live partner access and repository writes are outside this experiment.
