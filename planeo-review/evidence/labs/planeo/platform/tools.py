"""Install or verify a reversible native CompozyOS MCP overlay on a fresh Planeo pilot."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit

CREWS = {
    "demo-website": ("vote", "docker-voting-app-example", "VOTE-18"),
    "demo-presentation": ("shop", "demo-boutique-gitops", "SHOP-42"),
}
ROLES = ("de", "principal", "k8s", "docker", "github")
SERVICES = ("search", "github", "kubernetes")
NAMES = {"shared-" + name for name in SERVICES}
FIXTURE = Path(__file__).resolve().with_name("fixture_mcp.py")


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def safe_file(path):
    require(path == path.resolve(), f"Unexpected link at {path}")
    if path.exists():
        stat = path.stat()
        require(path.is_file() and stat.st_uid == os.getuid() and not (stat.st_mode & 0o077),
                f"Expected a user-owned private file at {path}")
        return path.read_text()
    return None


def replace(path, data):
    if data is None:
        path.unlink(missing_ok=True)
        return
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as handle:
        handle.write(data)
    os.replace(handle.name, path)


def sidecar(crew, service, routes):
    if routes is None:
        return {"command": sys.executable, "args": ["-I", str(FIXTURE), crew, service],
                "home_policy": "isolated"}
    url = routes[crew][service]
    require(isinstance(url, str) and re.fullmatch(r"https://[A-Za-z0-9.-]+(?::[0-9]+)?/[-A-Za-z0-9_./]+", url)
            and urlsplit(url).hostname and not urlsplit(url).hostname.endswith(".invalid"),
            "Use approved absolute HTTPS MCP URLs without credentials, query or fragment")
    return {"transport": "http", "url": url,
            "auth": {"registration": "auto", "scopes": [service + ".read"]}}


def desired(runtime, routes):
    if routes is not None:
        require(set(routes) == CREWS.keys() and all(set(r) == set(SERVICES) for r in routes.values()),
                "Expected a search, github and kubernetes endpoint per crew")
        require(len(set(url for r in routes.values() for url in r.values())) == 6,
                "Supply a distinct authorized route for each crew and service")
    files = {}
    for crew, (prefix, _, _) in CREWS.items():
        profile = runtime / "profiles" / crew
        path = profile / "mcp.json"
        old = safe_file(path)
        config = json.loads(old) if old is not None else {"mcpServers": {}}
        require(set(config) == {"mcpServers"} and set(config["mcpServers"]) <= {"crew-a2a"},
                f"Expected a fresh pilot profile in {crew}")
        for service in SERVICES:
            config["mcpServers"]["shared-" + service] = sidecar(crew, service, routes)
        files[path] = (old, json.dumps(config, indent=2) + "\n")
        for role in ROLES:
            alias = prefix + "-" + role
            path = profile / "agents" / alias / "AGENT.md"
            old = safe_file(path)
            require(old and old.startswith(f"---\nname: {alias}\n"), f"Missing pilot role {alias}")
            header, body = old[4:].split("\n---\n", 1)
            lines = header.splitlines()
            previous = [line for line in lines if line.startswith("mcp_servers:")]
            require(len(previous) <= 1 and "permissions: deny-all" in lines, "Unexpected agent policy")
            refs = json.loads(previous[0].split(":", 1)[1]) if previous else []
            require(not refs or (role == "principal" and refs == [{"name": "crew-a2a", "reference": True}]),
                    f"Inspect existing MCP permissions for {alias}")
            refs.extend({"name": name, "reference": True} for name in sorted(NAMES))
            lines = [line for line in lines if line not in previous]
            require(not any(line.startswith(("tools:", "toolsets:", "deny_tools:")) for line in lines),
                    f"Unexpected custom tools on {alias}")
            lines.append("mcp_servers: " + json.dumps(refs))
            allowed = [f"mcp__shared_{service}__{service}_evidence" for service in SERVICES]
            if any(ref["name"] == "crew-a2a" for ref in refs):
                allowed.append("mcp__crew_a2a__*")
            lines.append("tools: " + json.dumps(allowed))
            files[path] = (old, "---\n" + "\n".join(lines) + "\n---\n" + body)
    return files


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest() if text is not None else None


def install(root, routes):
    marker = root / "shared-tools.json"
    require(safe_file(marker) is None, "Already installed. Verify or remove the existing overlay first.")
    files = desired(root / "runtime", routes)
    state = {"fixture": routes is None, "files": {
        str(path.relative_to(root)): {"before": old, "after": digest(new)}
        for path, (old, new) in files.items()}}
    # Prepare every change first. Record originals locally before replacing any file.
    with marker.open("x") as out:
        json.dump(state, out, indent=2)
    for path, (old, new) in files.items():
        require(safe_file(path) == old, "Concurrent edit detected. Inspect shared-tools.json.")
        replace(path, new)
    print("Configured three servers per profile and ten explicit role ceilings. Run verify.")


def inspect(root, restore):
    marker = root / "shared-tools.json"
    require(safe_file(marker), "No shared tools installed for this lab")
    state = json.loads(marker.read_text())
    files = []
    for name, item in state["files"].items():
        path = root / name
        require(path.resolve().is_relative_to(root / "runtime" / "profiles"), "Invalid restore path")
        current = safe_file(path)
        if restore and current == item["before"]:
            continue
        require(digest(current) == item["after"], f"Local edit detected at {name}. Inspect before proceeding.")
        files.append((path, item["before"]))
    if restore:
        for path, old in files:
            replace(path, old)
        marker.unlink()
        print("Restored original agent definitions and MCP sidecars.")
    return state["fixture"]


def check_fixture(crew, service, ticket):
    wrong = next(data[2] for name, data in CREWS.items() if name != crew)
    binding = sidecar(crew, service, None)
    tool = service + "_evidence"

    def call(name, args):
        return ("tools/call", {"name": name, "arguments": args})

    probes = [
        ("initialize", {"protocolVersion": "2025-11-25", "clientInfo": {"name": "lab", "version": "1"},
                        "capabilities": {}}),
        ("notifications/initialized", {}), ("tools/list", {}),
        call(tool, {"ticket": ticket}), call(tool, {"ticket": wrong}),
        call(tool, {"ticket": ticket, "cluster": "other"}), call("write", {"ticket": ticket}),
    ]
    lines = [json.dumps({"jsonrpc": "2.0", "method": method, "params": params,
                         **({} if i == 1 else {"id": i})}) for i, (method, params) in enumerate(probes)]
    out = subprocess.check_output([binding["command"], *binding["args"]], text=True,
                                  input="\n".join(lines) + "\n", timeout=10, env={})
    replies = {r["id"]: r for r in map(json.loads, out.splitlines())}
    require(replies[2]["result"]["tools"][0]["name"] == tool
            and ticket in replies[3]["result"]["content"][0]["text"]
            and all(replies[i]["error"]["code"] == -32602 for i in (4, 5, 6)),
            "Unexpected fixture response")


def verify(root, fixture, exercise):
    env = {k: v for k, v in os.environ.items() if not k.startswith("COMPOZY_")}
    env["COMPOZY_HOME"] = str(root / "runtime")
    env["COMPOZY_UDS_PATH"] = str(root / "runtime" / "daemon.sock")

    def cli(*args):
        data = subprocess.check_output(["compozy", *args, "--json"], env=env, cwd=root, timeout=60)
        return json.loads(data)

    sessions = cli("session", "list", "--all", "--all-profiles", "--all-workspaces")["sessions"]
    for crew, (prefix, project, ticket) in CREWS.items():
        target = ["--profile", crew, "--workspace", project]
        for service in SERVICES:
            name = "shared-" + service
            check = cli("mcp", "check", name, "--scope", "profile", *target)
            status = check["runtime_status"]
            require(check["callable_in_sessions"] and status["state"] == "ready"
                    and status["tool_count"] == 1, f"Inspect the single-tool projection for {crew}/{name}")
            if fixture:
                expected = sidecar(crew, service, None)
                require(check.get("transport") == "stdio" and check.get("command") == expected["command"]
                        and check["args"] == expected["args"] and check["home_policy"] == "isolated",
                        f"Refusing unexpected fixture command for {name}")
                check_fixture(crew, service, ticket)
            print(crew, name, "ready", "fixture checks passed" if fixture else "discovery only")
        for role in ROLES:
            alias = prefix + "-" + role
            for _ in range(20):
                result = cli("agent", "info", alias, *target)
                names = {s["name"] for s in result.get("mcp_servers", []) if s.get("reference")}
                if NAMES <= names:
                    break
                time.sleep(0.2)
            require(result.get("layer") == "profile" and result["permissions"] == "deny-all"
                    and NAMES <= names and names - NAMES <= ({"crew-a2a"} if role == "principal" else set()),
                    f"Unexpected agent binding for {alias}")
            expected_ids = {f"mcp__shared_{service}__{service}_evidence" for service in SERVICES}
            policy = expected_ids | ({"mcp__crew_a2a__*"} if "crew-a2a" in names else set())
            require(set(result.get("tools", [])) == policy, f"Unexpected hosted allowlist on {alias}")
            selected = [s for s in sessions if s["profile_name"] == crew and s["agent_name"] == alias
                        and s.get("branch") == alias and s["workspace_id"] == result["workspace_id"]]
            require(len(selected) == 1, f"Need exactly one seeded session for {alias}")
            scope = [*target, "--session", selected[0]["id"]]
            # Profile discovery can finish before the asynchronous catalog refresh.
            for _ in range(25):
                catalog = cli("tool", "list", *scope)["tools"]
                if expected_ids <= {item["descriptor"]["tool_id"] for item in catalog}:
                    break
                time.sleep(0.2)
            for tool in sorted(expected_ids):
                info = cli("tool", "info", tool, *scope)["tool"]
                desc = info["descriptor"]
                require(desc["source"]["scope"] == "profile" and desc["access"] == "read"
                        and desc["read_only"] and not desc["destructive"]
                        and info["decision"]["visible_to_session"] and info["decision"]["callable"],
                        f"Inspect scope and read-only availability of {tool} on {alias}")
                if exercise:
                    service = tool.split("__")[1].removeprefix("shared_")
                    require(desc["description"] == f"Read synthetic {service} evidence for {ticket}."
                            and info["decision"]["approval_required"], "Expected an approval-gated fixture")
                    args = [tool, *scope, "--input", json.dumps({"ticket": ticket})]
                    token = cli("tool", "approve", *args)["approval"]["approval_token"]
                    # Never include one-shot tokens in logs or exception text.
                    response = subprocess.run(["compozy", "tool", "invoke", *args, "--approval-token",
                                               token, "--json"], env=env, cwd=root, capture_output=True)
                    require(response.returncode == 0, f"Fixture invocation failed on {alias}")
                    data = json.loads(response.stdout)
                    require(data.get("status") == "completed" and "Fixture · " + ticket in data["result"]["preview"],
                            f"Unexpected reply for {alias}")
            print(crew, alias, *sorted(names), "3 native calls" if exercise else "read-only discovery")
    cto = cli("agent", "info", "planeo-cto", "--profile", "planeo-org", "--workspace", "planeo.dev")
    require(not NAMES.intersection(s["name"] for s in cto.get("mcp_servers", [])), "Unexpected CTO grant")
    print("Verified 10 agent definitions and CTO exclusion. No model inference.")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("install").add_argument("--routes", type=Path)
    commands.add_parser("verify").add_argument("--exercise-fixtures", action="store_true")
    commands.add_parser("remove")
    opts = parser.parse_args()
    root = opts.root.resolve()
    require(root.is_dir() and root.stat().st_uid == os.getuid() and not (root.stat().st_mode & 0o077),
            "Expected a private Planeo pilot home")
    lab = json.loads(safe_file(root / "lab.json") or "{}")
    require("native" in lab and "port" in lab, "Use a lab created by planeo/setup.py")
    if opts.action == "install":
        if opts.routes:
            require(lab["native"], "External endpoints require a separate native pilot")
        install(root, json.loads(opts.routes.read_text()) if opts.routes else None)
    elif opts.action == "verify":
        fixture = inspect(root, False)
        require(not opts.exercise_fixtures or (fixture and not lab["native"]),
                "One-shot approval exercise is only available on local ACP fixture labs")
        verify(root, fixture, opts.exercise_fixtures)
    else:
        inspect(root, True)
