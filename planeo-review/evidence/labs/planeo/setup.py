"""Populate an isolated CompozyOS home using the native CLI. No app or server of our own."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
import time


CATALOG = Path(__file__).with_name("crews.json")
FIXTURE = """
[providers.planeo-lab]
command = "acpmock-driver"
display_name = "Planeo fixture"
auth_mode = "none"
none_security = "local_transport"

[providers.planeo-lab.models]
default = "planeo-fixture"

[[providers.planeo-lab.models.curated]]
id = "planeo-fixture"
display_name = "Planeo fixture"
"""


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data if isinstance(data, str) else json.dumps(data, indent=2) + "\n")


def run(*args, cwd=None, capture=False):
    proc = subprocess.run(args, cwd=cwd, text=True, check=True,
                          stdout=subprocess.PIPE if capture else None)
    return json.loads(proc.stdout) if capture else None


def cli(*args, profile=None):
    return run("compozy", *(["--profile", profile] if profile else []),
               *args, "--json", cwd=root, capture=True)


def register(repo, group, extra=None):
    name = repo.split("/")[-1]
    path = root / "repos" / name
    run("git", "init", "-qb", "main", path)
    save(path / "README.md", f"# {name}\n\nSynthetic placeholder for {repo}. No source code.\n")
    run("git", "add", "README.md", cwd=path)
    run("git", "-c", "user.name=Planeo Lab", "-c", "user.email=lab@example.invalid",
        "commit", "--no-gpg-sign", "-qm", "Initialize synthetic workspace", cwd=path)
    cli("workspace", "add", path, "--name", name, *(["--add-dir", extra] if extra else []))
    cli("workspace", "move", name, "--folder", group)
    return path


def define(profile, alias, label, provider, instruction, reply):
    directory = home / "profiles" / profile / "agents" / alias
    command = ""
    if not config["native"]:
        driver = shutil.which("acpmock-driver")
        fixture = directory / "fixture.json"
        save(fixture, {"version": 2, "agents": [{
            "name": alias, "provider": "acpmock", "permissions": "deny-all",
            "turns": [{"name": "report", "match": {"turn_source": "user", "user_text_contains": "Fixture report ·"},
                       "steps": [{"kind": "assistant", "text": "Fixture · Report received for human review."}]},
                      {"name": "brief", "match": {"turn_source": "user"},
                       "steps": [{"kind": "assistant", "text": "Fixture report · " + reply}]},
                      {"name": "notification", "match": {"turn_source": "synthetic"},
                       "steps": [{"kind": "assistant", "text": "Fixture · Child notification received. Hold for human review."}]}],
            "config_options": [{"id": "model", "name": "Model", "current": "planeo-fixture",
                                "values": [{"value": "planeo-fixture", "label": "Fixture"}]}]
        }]})
        provider = "planeo-lab"
        command = "command: " + json.dumps(f"{driver} --fixture {fixture} --agent {alias}") + "\n"
    if config["bridge"] and alias.endswith("-principal"):
        instruction += "\n\nAsk only the other roles for this crew. Never route a request back to yourself."
        command += 'mcp_servers: [{"name":"crew-a2a","reference":true}]\n'
    save(directory / "AGENT.md", f"""---
name: {alias}
display_name: {json.dumps(label)}
category_path: {json.dumps([catalog["organization"], profile])}
provider: {provider}
{command}permissions: deny-all
---
{instruction}

Use only the supplied synthetic facts. Report missing evidence. Never make changes,
post externally, merge, deploy or request credentials. Do not assume access to other sessions.
If a human check is needed, identify this role, ticket, worktree, reason and expected result.
Ask the operator to review it in the session terminal. Never work around a denied operation.
""")


def seed(profile, crew, roles):
    def scoped(*args):
        return cli(*args, profile=profile)

    group = scoped("workspace", "folder", "create", profile if profile != "planeo-org"
               else catalog["organization"])["id"]
    extra = register(crew["additional"], group) if "additional" in crew else None
    workspace = register(crew["repository"], group, extra).name
    ticket = crew["ticket"]
    folder = scoped("session", "folder", "create", ticket, "--workspace", workspace)["id"]
    if config["bridge"] and profile != "planeo-org":
        server = {"command": "node", "args": [config["bridge"], profile, config["gateway"]]}
        save(home / "profiles" / profile / "mcp.json", {"mcpServers": {"crew-a2a": server}})
        result = scoped("mcp", "check", "crew-a2a", "--scope", "profile", "--workspace", workspace)
        status = result["runtime_status"]
        print(profile, "MCP discovery", status, flush=True)
        if not result["callable_in_sessions"] or status["state"] != "ready" or status["tool_count"] != 5:
            sys.exit("Expected five callable tools from the existing crew bridge")
    ids = {}
    reports = []
    for key in (["cto"] if profile == "planeo-org" else ["de", "principal", "k8s", "docker", "github"]):
        role = roles[key]
        title, provider, job = role["title"], role["provider"], role["brief"]
        spec = crew["assignments"][key]
        step, reply = spec["step"], spec["report"]
        alias = crew["prefix"].lower() + "-" + key
        label = crew["prefix"] + " " + title
        define(profile, alias, label, provider, f"{job}\n\n{ticket} · {crew['scope']}", reply)
        # Let the daemon refresh profile files before allocating a worktree.
        for attempt in range(40):
            probe = subprocess.run(["compozy", "--profile", profile, "agent", "info", alias,
                                    "--workspace", workspace, "--json"], cwd=root, capture_output=True)
            if probe.returncode == 0:
                break
            time.sleep(0.15)
        else:
            sys.exit(probe.stderr.decode())
        parent = {"principal": "de", "k8s": "principal", "docker": "principal",
                  "github": "principal"}.get(key)
        session = scoped("session", "new", "--workspace", workspace, "--agent", alias,
                     "--name", f"{ticket} · {key.upper()} · {step}", "--folder", folder,
                     "--new-worktree=" + alias, *(["--parent", ids[parent]] if parent else []))
        sid = ids[key] = session["id"]
        terminal = scoped("terminal", "open", "--workspace", workspace, "--session", sid,
                      "--worktree", alias, "--title", label + " · " + ticket, "--detach")["terminal"]
        if not config["native"]:
            mid = "msg_" + alias
            source = ["--from-session", ids[parent], "--message-id", mid,
                      "--idempotency-key", mid] if parent else []
            events = scoped("session", "prompt", sid, f"{step}. {crew['scope']}", *source)
            text = next((e.get("text") for e in events if e.get("type") == "agent_message"
                         and reply in e.get("text", "")), None)
            if not text:
                sys.exit(f"Missing fixture response for {alias}")
            if parent:
                reports.append((ids[parent], sid, mid, text))
        print(profile, alias, sid, terminal["id"], flush=True)

    # Return the specialists' messages before the Principal's brief. Keep the original sender IDs.
    for target, sender, mid, text in sorted(reports, key=lambda row: row[0] == ids["de"]):
        if target == ids["de"]:
            text = "\n".join(t for _, _, _, t in reports)
        scoped("session", "prompt", target, text, "--from-session", sender,
           "--in-reply-to", mid, "--queue")


def populate():
    cli("onboarding", "complete")
    cli("profile", "create", "planeo-org", "--color", "#5180cc", "--icon", "globe")
    seed("planeo-org", {"repository": "planeo.dev", "ticket": "ORG", "prefix": "Planeo",
                     "scope": "Human-approved crew summaries only.",
                     "assignments": {"cto": {"step": "Review both crew reports",
                                             "report": "Await approved VOTE-18 and SHOP-42 summaries."}}},
         {"cto": {"title": "Virtual CTO", "provider": "codex",
                  "brief": "Compare evidence gaps across the two supplied briefs."}})
    for profile, crew in catalog["crews"].items():
        color = "#168474" if profile == "demo-website" else "#7965cc"
        cli("profile", "create", profile, "--color", color, "--icon", "globe")
        seed(profile, crew, catalog["roles"])
    cli("profile", "use", "demo-website")


def verify(reopen=False):
    roots = {w["id"]: Path(w["root_dir"]) for w in cli("workspace", "list")}
    sessions = cli("session", "list", "--all", "--all-profiles", "--all-workspaces")["sessions"]
    for profile, crew in [("planeo-org", {"repository": "planeo.dev", "prefix": "Planeo"}),
                          *catalog["crews"].items()]:
        workspace = crew["repository"].split("/")[-1]
        terminals = cli("terminal", "list", "--workspace", workspace, profile=profile)["terminals"]
        by_agent = {s["agent_name"]: s for s in sessions if s["profile_name"] == profile
                    and roots.get(s["workspace_id"]) == root / "repos" / workspace
                    and s.get("branch") == s["agent_name"]}
        prefix = crew["prefix"].lower() + "-"
        for role in (["cto"] if profile == "planeo-org" else catalog["roles"]):
            alias = prefix + role
            if alias not in by_agent:
                sys.exit(f"Missing session or changed branch for {alias}. Inspect the lab manually.")
            s = by_agent[alias]
            parent = "de" if role == "principal" else "principal" if role not in ("cto", "de") else None
            if parent and s["lineage"]["parent_session_id"] != by_agent[prefix + parent]["id"]:
                sys.exit(f"Unexpected parent for {alias}")
            provider = "codex" if role == "cto" else catalog["roles"][role]["provider"]
            expected = provider if config["native"] else "planeo-lab"
            if s["runtime"]["requested"]["provider"] != expected:
                sys.exit(f"Unexpected provider for {alias}")
            if not s["worktree_id"] or roots.get(s["workspace_id"]) != root / "repos" / workspace:
                sys.exit(f"Check workspace and worktree for {alias}")
            matches = [t for t in terminals if (t.get("owner") or {}).get("session_id") == s["id"]
                       and t["state"] == "running" and Path(t["cwd"]).name == alias]
            if not matches and reopen:
                title = "Planeo Virtual CTO · ORG" if role == "cto" else (
                    crew["prefix"] + " " + catalog["roles"][role]["title"] + " · " + crew["ticket"])
                matches = [cli("terminal", "open", "--workspace", workspace, "--session", s["id"],
                               "--worktree", s["worktree_id"], "--title", title, "--detach",
                               profile=profile)["terminal"]]
            if not matches or matches[0]["state"] != "running" or matches[0]["mode"] != "pty":
                sys.exit(f"No running PTY for {alias}. Inspect it, then use reopen to start a new shell.")
            print(profile, alias, expected, s["board_column"], s["id"], matches[0]["id"])


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--root", required=True, type=Path)
commands = parser.add_subparsers(dest="command", required=True)
init = commands.add_parser("init")
init.add_argument("--port", type=int, default=43817)
init.add_argument("--native", action="store_true", help="Use built-in Claude and Codex. Never auto-prompt.")
init.add_argument("--bridge", type=Path, help="Trusted checkout of the Friday pilot")
init.add_argument("--gateway-file", type=Path, help="Use approved routes instead of bridge stubs")
for name in ["start", "stop", "verify", "reopen"]:
    commands.add_parser(name)
commands.add_parser("cli").add_argument("args", nargs=argparse.REMAINDER)
opts = parser.parse_args()
os.umask(0o077)
catalog = json.loads(CATALOG.read_text())
root = opts.root.resolve()
home = root / "runtime"
uds = home / "daemon.sock"
marker = root / "lab.json"
if not re.fullmatch(r"[/a-zA-Z0-9_.-]+", str(root)) or len(str(uds)) >= 100:
    sys.exit("Use a short private path without spaces or shell punctuation")
if opts.command == "init":
    if root.exists():
        sys.exit("Choose a new --root. This command never replaces an existing directory.")
    if not 1024 <= opts.port <= 65535:
        parser.error("Choose an unprivileged port")
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", opts.port))
    bridge = opts.bridge.resolve() / "planeo/remote/mcp.mjs" if opts.bridge else None
    if bridge and not bridge.is_file():
        parser.error("Missing planeo/remote/mcp.mjs")
    if opts.gateway_file and not opts.native:
        parser.error("Select --native for a gateway. Fixtures only use the local stub.")
    if opts.gateway_file and (not bridge or not opts.gateway_file.is_file()):
        parser.error("--gateway-file requires --bridge and an existing private route file")
    for tool in ["git", "compozy", *([] if opts.native else ["acpmock-driver"]),
                 *(["node"] if bridge else [])]:
        path = shutil.which(tool)
        if not path or not re.fullmatch(r"[/a-zA-Z0-9_.-]+", path) or not Path(path).is_absolute():
            parser.error(f"Put {tool} on PATH in a trusted absolute directory without spaces")
    root.mkdir(parents=True)
    save(marker, {"port": opts.port, "native": opts.native, "bridge": str(bridge) if bridge else None,
                  "gateway": str(opts.gateway_file.resolve()) if opts.gateway_file else "stub"})
    save(home / "config.toml", f"""[http]
host = "127.0.0.1"
port = {opts.port}
[daemon]
socket = "{uds}"
[provider_usage]
enabled = false
[app]
update_check = false
[permissions]
mode = "deny-all"
""" + ("" if opts.native else FIXTURE))
config = json.loads(marker.read_text())
for key in list(os.environ):
    if key.startswith("COMPOZY_"):
        del os.environ[key]
if not config["native"]:
    private = root / "home"
    private.mkdir(exist_ok=True)
    keep = {"PATH", "LANG", "TERM", "SHELL", "TMPDIR", "USER", "LOGNAME", "LC_ALL", "TZ"}
    for key in set(os.environ) - keep:
        del os.environ[key]
    os.environ["HOME"] = str(private)
os.environ.update(COMPOZY_HOME=str(home), COMPOZY_UDS_PATH=str(uds),
                  COMPOZY_HTTP_PORT=str(config["port"]))
if opts.command in ("init", "start"):
    run("compozy", "daemon", "start", cwd=root)
    if opts.command == "init":
        populate()
        verify()
    print(f"CompozyOS http://127.0.0.1:{config['port']}/")
elif opts.command == "stop":
    run("compozy", "daemon", "stop", cwd=root)
elif opts.command in ("verify", "reopen"):
    verify(opts.command == "reopen")
else:
    os.chdir(root)
    os.execvp("compozy", ["compozy", *opts.args])
