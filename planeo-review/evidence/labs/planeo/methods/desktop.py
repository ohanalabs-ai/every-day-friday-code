"""Bind only the Principals in a fresh Compozy pilot to the signed local rehearsal."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from staff import ROOT, require

BINDINGS = (("demo-website", "vote-principal", "docker-voting-app-example", "VOTE-18"),
            ("demo-presentation", "shop-principal", "demo-boutique-gitops", "SHOP-42"))
TOOL = "mcp__planeo_review__review_ticket"


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--friday", required=True, type=Path)
    p.add_argument("--exercise-fixtures", action="store_true")
    args = p.parse_args()
    root = args.root.resolve(strict=True)
    friday = args.friday.resolve(strict=True)
    require((friday/"planeo/remote/mcp.mjs").is_file(), "missing approved Friday bridge")
    require((ROOT.parent/"receipts/receipt.py").is_file(), "include the receipts module")
    sys.path.insert(0, str(ROOT.parent/"receipts"))
    from receipt import verify, event_rows

    def private(path):
        require(path.resolve() == path and path.stat().st_uid == os.getuid() and
                path.is_file() and path.stat().st_nlink == 1 and not path.stat().st_mode & 0o077,
                "unexpected pilot file")
        return path.read_text()

    marker = json.loads(private(root/"lab.json"))
    require(marker["native"] is False and not marker["bridge"], "use an empty fixture pilot")
    command = [sys.executable, str(ROOT.parent/"setup.py"), "--root", str(root), "cli"]

    def cli(*args):
        proc = subprocess.run([*command, *args, "--json"], capture_output=True, timeout=100)
        require(proc.returncode == 0, "inspect pilot logs for " + args[0] + " " + args[1])
        return json.loads(proc.stdout)

    sessions = cli("session", "list", "--all", "--all-profiles", "--all-workspaces")["sessions"]
    updates = []
    for crew, alias, ws, ticket in BINDINGS:
        profile = root/"runtime/profiles"/crew
        agent = profile/"agents"/alias/"AGENT.md"
        mcp = profile/"mcp.json"
        raw = private(agent)
        header, body = raw[4:].split("\n---\n", 1)
        require(not mcp.exists() and not mcp.is_symlink() and raw.startswith("---\nname: "+alias+"\n")
                and "permissions: deny-all" in header and "provider: planeo-lab" in header and
                not any(x in header for x in ("mcp_servers:", "tools:", "toolsets:")), "use fresh profiles")
        state, anchors = root/"runs"/crew, root/"anchors"/crew
        desc = {"command": sys.executable, "args": ["-E", "-s", str(ROOT/"remote.py"), "--crew", crew,
                "--state", str(state), "--trust-dir", str(anchors), "--transport", "stub", "--friday", str(friday)],
                "home_policy": "isolated"}
        header += '\nmcp_servers: [{"name":"planeo-review","reference":true}]\ntools: ["' + TOOL + '"]'
        updates.append((agent, mcp, "---\n"+header+"\n---\n"+body, desc))
    for agent, mcp, text, desc in updates:
        with mcp.open("x") as file:
            json.dump({"mcpServers":{"planeo-review":desc}}, file)
        agent.write_text(text)

    for (crew, alias, ws, ticket), (_, _, _, desc) in zip(BINDINGS, updates):
        target = ["--profile", crew, "--workspace", ws]
        found = cli("mcp", "check", "planeo-review", "--scope", "profile", *target)
        require(found["callable_in_sessions"] and found["runtime_status"]["tool_count"] == 1
                and all(found[k] == v for k,v in desc.items()), "unexpected sidecar")
        session, = [s["id"] for s in sessions if s["profile_name"] == crew and s["agent_name"] == alias
                   and s["branch"] == alias]
        scope = [*target, "--session", session]
        for _ in range(30):
            if TOOL in [e["descriptor"]["tool_id"] for e in cli("tool","list",*scope)["tools"]]:
                break
            time.sleep(.2)
        tool = cli("tool", "info", TOOL, *scope)["tool"]
        require(tool["decision"]["approval_required"] and tool["decision"]["callable"]
                and tool["descriptor"]["input_schema"]["properties"]["ticket"]["enum"] == [ticket],
                "unexpected grant")
        print(ticket, "ready, approval required")
        if args.exercise_fixtures:
            payload = [TOOL, *scope, "--input", json.dumps(dict(ticket=ticket,method="auto"))]
            grant = cli("tool", "approve", *payload)["approval"]["approval_token"]
            result = cli("tool", "invoke", *payload, "--approval-token", grant)
            reply = result["result"]["structured"]
            require(result["status"] == "completed" and reply["ticket"] == ticket
                    and reply["transport"] == "stub" and reply["signed"] and reply["status"] == "awaiting_human"
                    and len(reply["run"]) == 32 and all(c in "0123456789abcdef" for c in reply["run"]),
                    "unexpected reply")
            run = root/"runs"/crew/reply["run"]
            checked = verify(run/"receipts", root/"anchors"/crew/(reply["run"]+".json"), event_rows(str(run/"events.jsonl")))
            require(checked["verified"] and checked["source_compared"], "receipt mismatch")
            print(ticket, reply["run"], "verified", checked["count"], reply["status"])


if __name__ == "__main__":
    main()
