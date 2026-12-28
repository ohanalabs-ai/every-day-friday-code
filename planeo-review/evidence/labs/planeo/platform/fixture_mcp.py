"""Three read-only MCP fixtures. No network, disk, command execution or caller-selected tenant."""

import json
import sys

# No customer repositories or live clusters. The trusted sidecar fixes both the crew and tool.
FACTS = {
    "demo-website": {
        "ticket": "VOTE-18",
        "search": "V1 reports readiness. V2 lacks a digest and SBOM.",
        "github": "docker-voting-app-example has no supplied build revision.",
        "kubernetes": "vote:demo reports Ready. Deployed image identity is unknown.",
    },
    "demo-presentation": {
        "ticket": "SHOP-42",
        "search": "S1 links checkout and payment. S2 lacks test results.",
        "github": "Review demo-boutique-gitops and gcp-microservices-demo together.",
        "kubernetes": "payment:demo is a checkout dependency. Candidate rollout unverified.",
    },
}


def respond(crew, service, request):
    facts = FACTS[crew]
    ticket = facts["ticket"]
    name = service + "_evidence"
    method = request.get("method")
    params = request.get("params", {})
    if method == "initialize":
        protocol = params.get("protocolVersion", "")
        versions = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
        return {"protocolVersion": protocol if protocol in versions else versions[0],
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "fixture-" + service, "version": "1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [{
            "name": name, "description": f"Read synthetic {service} evidence for {ticket}.",
            "annotations": {"readOnlyHint": True, "destructiveHint": False, "openWorldHint": False},
            "inputSchema": {"type": "object", "required": ["ticket"], "additionalProperties": False,
                            "properties": {"ticket": {"type": "string", "enum": [ticket]}}},
        }]}
    if method == "tools/call":
        if params.get("name") != name or params.get("arguments") != {"ticket": ticket}:
            raise ValueError
        return {"content": [{"type": "text", "text": f"Fixture · {ticket} · {facts[service]}"}],
                "isError": False}
    raise LookupError


if __name__ == "__main__":
    crew, service = sys.argv[1:]
    if service not in ("search", "github", "kubernetes") or crew not in FACTS:
        sys.exit("Unknown fixture binding")
    for line in sys.stdin:
        output = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or request.get("jsonrpc") != "2.0":
                raise ValueError
            if "id" not in request:
                continue
            output["id"] = request["id"]
            output["result"] = respond(crew, service, request)
        except LookupError:
            output["error"] = {"code": -32601, "message": "Unknown method"}
        except (ValueError, AttributeError, TypeError):
            output["error"] = {"code": -32602, "message": "Invalid request or scope"}
        print(json.dumps(output), flush=True)
