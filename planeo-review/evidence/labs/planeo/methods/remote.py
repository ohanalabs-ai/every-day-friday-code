"""MCP stdio skill endpoint. The host selects the crew, data and execution ceiling."""
import argparse
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import uuid

from execute import execute
from staff import METHODS, CREWS, ROOT, plan, require

# Operator-selected cases. Clients cannot supply commands, tokens, paths, prompts or destinations.
CASES = {"demo-website": "vote", "demo-presentation": "shop"}


def handle(msg, config):
    method = msg.get("method")
    if method == "initialize":
        offered = msg["params"].get("protocolVersion")
        return {"protocolVersion":offered if offered in ("2024-11-05","2025-03-26","2025-06-18","2025-11-25")
                else "2025-11-25", "capabilities":{"tools":{}},
                "serverInfo":{"name":"planeo-crew-review","version":"1.0.0"}}
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools":[{"name":"review_ticket",
            "description":"Run a synthetic review and log evidence. No repository edits or merge. Use auto unless directed.",
            "annotations":{"readOnlyHint":False, "destructiveHint":False, "openWorldHint":True},
            "inputSchema":{"type":"object","properties":{
                "ticket":{"type":"string","enum":[config.job["ticket"]]},
                "method":{"type":"string","enum":list(METHODS)}},
                "required":["ticket","method"],"additionalProperties":False}}]}
    if method != "tools/call":
        raise LookupError
    params = msg["params"]
    a = params["arguments"]
    require(params["name"] == "review_ticket" and set(a) == {"method","ticket"}
            and a["ticket"] == config.job["ticket"], "out of scope")
    run = uuid.uuid4().hex
    args = SimpleNamespace(**vars(config), out=config.state/run, trust=config.trust_dir/(run+".json"))
    decision = plan(args.job, a["method"])
    answer = execute(args.job, decision, args)
    # Return only the bounded handoff. Keep plan, roster, trace and evaluator instructions on the host.
    summary = {"ticket":a["ticket"], "run":run, "transport":args.transport,
               "status":answer["status"],"summary":answer["reports"].get("summary",answer["reports"].get("single")),
               "signed":args.sign != "off"}
    return {"content":[{"type":"text","text":json.dumps(summary)}], "structuredContent":summary}


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--crew", choices=CREWS, required=True)
    p.add_argument("--state", type=Path, required=True)
    p.add_argument("--trust-dir", type=Path, required=True)
    p.add_argument("--transport", choices=["fixture","stub","gateway","kind"], default="fixture")
    p.add_argument("--friday", type=Path)
    p.add_argument("--routes", type=Path)
    p.add_argument("--sign", choices=["combined","custody","openexecution","off"], default="combined")
    p.add_argument("--confirm", action="store_true", help="Preauthorize only the fixed synthetic cases on this host")
    args = p.parse_args()
    args.job = json.loads((ROOT/"cases"/(CASES[args.crew]+".json")).read_text())
    args.state.mkdir(mode=0o700, parents=True, exist_ok=True)
    args.trust_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(not args.trust_dir.resolve().is_relative_to(args.state.resolve()), "keep pins separately")
    for line in sys.stdin:
        response = {"jsonrpc":"2.0","id":None}
        try:
            message = json.loads(line)
            if "id" not in message:
                continue
            response["id"] = message["id"]
            require(message.get("jsonrpc") == "2.0", "version mismatch")
            response["result"] = handle(message, args)
        except Exception:
            response["error"] = {"code":-32603,"message":"Rejected or unsuccessful review. Check scope and host logs."}
        print(json.dumps(response), flush=True)


if __name__ == "__main__":
    main()
