"""Drive the upstream Agent Custody stdio gateway against the existing Friday MCP fixture."""
import argparse
import base64
import hashlib
import json
import os
import select
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from agent_custody.verify import Trust, load_public_key, read_log, verify_bundle
from receipt import Recorder, digest, load, parse, require, save, verify

TEAMS = {"demo-website": ("Vote", "VOTE-18"), "demo-presentation": ("Shop", "SHOP-42")}


def exchange(p, method, params, number=None):
    body = dict(jsonrpc="2.0", method=method, params=params)
    if number is not None:
        body["id"] = number
    print(json.dumps(body), file=p.stdin, flush=True)
    if number is None:
        return
    require(select.select([p.stdout], [], [], 30)[0], f"timeout in {method}")
    data = parse(p.stdout.readline())
    require(data.get("id") == number and "result" in data, f"gateway RPC failed in {method}")
    return data["result"]


def probe(friday, crew, output):
    name, ticket = TEAMS[crew]
    tool = f"ask_{name}K8s"
    caller = f"{name}Principal"
    entry = friday.resolve() / "planeo/remote/mcp.mjs"
    require(entry.is_file(), "missing Friday bridge")
    cli = Path(sys.prefix) / "node/node_modules/.bin/agent-custody"
    output = output.absolute()
    output.mkdir(mode=0o700)
    with TemporaryDirectory() as tmp:
        private = Path(tmp)
        env = {"HOME": tmp, "PATH": os.environ["PATH"]}

        def configure(*args):
            subprocess.run([cli, *args], cwd=tmp, stdout=subprocess.DEVNULL, check=True, env=env)

        for signer in ["principal", "gateway"]:
            configure("keygen", "--dir", tmp, "--name", signer)
            shutil.copy(private / f"{signer}.pub", output)
        trust = Trust(issuer=[load_public_key((private / "gateway.pub").read_bytes())],
                      principal=[load_public_key((private / "principal.pub").read_bytes())])
        configure("grant", "--key", "principal.key", "--principal", "lab-operator",
                  "--agent", caller, "--scopes", tool, "--ttl-hours", "1", "--out", "grant.json")
        policy = (f'permit(principal, action == Action::"{tool}", resource) '
                  'when { context.args.action == "send" };')
        (output / "policy.cedar").write_text(policy + "\n")
        save(private / "gateway.json", {
            "identity": {"keyFile": "gateway.key"},
            "upstream": {"command": shutil.which("node"), "args": [str(entry), crew, "stub"]},
            "grantFile": "grant.json", "trustedPrincipalKeys": ["principal.pub"],
            "policyFile": str(output / "policy.cedar"),
            "receiptsDir": str(output / "receipts"), "logFile": str(output / "log.jsonl"),
        })
        with subprocess.Popen([cli, "gateway", "--config", "gateway.json"], cwd=tmp, env=env,
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as process:
            try:
                exchange(process, "initialize", {"protocolVersion": "2025-11-25", "capabilities": {},
                         "clientInfo": {"name": "planeo-lab", "version": "1"}}, 1)
                exchange(process, "notifications/initialized", {})
                listed = exchange(process, "tools/list", {}, 2)["tools"]
                require([t["name"] for t in listed] == [tool], "scope did not filter to one tool")

                def call(action, number):
                    args = {"conversation": "demo", "action": action, "text": "Explain synthetic readiness."}
                    return exchange(process, "tools/call", {"name": tool, "arguments": args}, number)

                ok = call("send", 3)
                require(not ok.get("isError") and ticket in json.dumps(ok), "allowed tool failed")
                require(call("new", 4).get("isError"), "unexpected policy bypass")
            finally:
                process.stdin.close()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.terminate()

    return inspect(crew, output, trust)


def inspect(crew, output, trust=None):
    name, ticket = TEAMS[crew]
    caller, tool = f"{name}Principal", f"ask_{name}K8s"
    pub = {key: (output / f"{key}.pub").read_bytes() for key in ("gateway", "principal")}
    if trust is None:
        # In offline mode these keys are candidates only. Require the externally pinned chain below.
        trust = Trust(issuer=[load_public_key(pub["gateway"])], principal=[load_public_key(pub["principal"])])
    policy_hash = hashlib.sha256((output / "policy.cedar").read_bytes()).hexdigest()
    log = read_log(output / "log.jsonl")
    require(len(log) == 2, "expected two gateway entries")
    ordered = {}

    outcomes = []
    for path in (output / "receipts").glob("*.json"):
        bundle = load(path)
        report = verify_bundle(bundle, trust, log=log)
        require(report.ok, f"gateway proof failed {report.failing}")
        pred = parse(base64.b64decode(bundle["envelope"]["payload"]))["predicate"]
        require(pred["agent"]["id"] == caller and pred["tool"]["name"] == tool, "unexpected identity")
        require(pred["agent"]["provenance"] == "attested"
                and pred["principal"]["provenance"] == "attested"
                and pred["execution"]["provenance"] == "observed", "unexpected evidence class")
        status = pred["execution"]["status"]
        expected = "allow" if status == "executed" else "deny"
        require(pred["policy"]["decision"] == expected and not pred["policy"]["errors"],
                "unexpected policy result")
        require(pred["policy"]["policyDigest"] == policy_hash, "unexpected policy")
        require(pred["principal"]["id"] == "lab-operator", "unexpected operator")
        outcomes.append(status)
        leaf = bundle["inclusion"]["leafIndex"]
        ordered[leaf] = {
            "id": pred["receiptId"], "actor": caller, "status": status, "tool": tool,
            "input": pred["request"]["args"], "output": pred["execution"],
            "ticket": ticket, "observed_at": pred["timestamp"], "custody_bundle_sha256": digest(bundle),
            "key_fingerprints": {k: hashlib.sha256(v).hexdigest() for k, v in pub.items()},
        }
    require(sorted(outcomes) == ["denied", "executed"], f"unexpected outcomes {outcomes}")
    require(ordered[0]["status"] == "executed" and ordered[1]["status"] == "denied", "order mismatch")
    return [ordered[0], ordered[1]]


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--friday", type=Path, help="Trusted location of the Friday fixture")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--seal", type=Path, help="Also seal the observed receipts, creating an external trust file")
    modes.add_argument("--check", type=Path, help="Offline verification using the pinned external trust file")
    parser.add_argument("--crew", choices=TEAMS, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    chain = args.out / "chain"
    if args.check:
        require(not args.check.resolve().is_relative_to(args.out.resolve()), "trust must be external")
        print(verify(chain, args.check, inspect(args.crew, args.out)))
    else:
        require(args.friday, "supply the trusted Friday fixture")
        if args.seal:
            require(not args.seal.resolve().is_relative_to(args.out.resolve()), "trust must be external")
        rows = probe(args.friday, args.crew, args.out)
        print(f"PASS {args.crew} only exposes {rows[0]['tool']}. Verified executed and denied receipts.")
        if args.seal:
            with Recorder("openexecution", chain, args.seal) as recorder:
                for row in rows:
                    recorder.append(row)
            print(verify(chain, args.seal, rows))
