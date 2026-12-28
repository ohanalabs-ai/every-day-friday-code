"""Check installed ACP adapters. Only send initialize in an empty temporary home."""

import argparse
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import tempfile
import time


def initialize(executable, home):
    for subdir in (".codex", ".claude"):
        (Path(home) / subdir).mkdir(mode=0o700)
    env = {"PATH": os.environ["PATH"], "HOME": home, "CODEX_HOME": f"{home}/.codex",
           "CLAUDE_CONFIG_DIR": f"{home}/.claude", "LANG": "en_US.UTF-8",
           "DISABLE_TELEMETRY": "1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    proc = subprocess.Popen([executable], cwd=home, env=env, text=True, start_new_session=True,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        request = {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                   "params": {"protocolVersion": 1, "clientCapabilities": {},
                              "clientInfo": {"name": "crew-check", "version": "1"}}}
        print(json.dumps(request), file=proc.stdin, flush=True)
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if not select.select([proc.stdout], [], [], 1)[0]:
                continue
            line = proc.stdout.readline()
            if not line:
                break
            response = json.loads(line)
            if response.get("id") == 1:
                result = response.get("result", {})
                if result.get("protocolVersion") != 1:
                    raise SystemExit(f"Unexpected initialize response from {executable.name}")
                methods = [item["id"] for item in result.get("authMethods", [])]
                print(executable.name, "ACP v1", result.get("agentInfo", {}), "auth IDs", methods)
                return
        raise SystemExit(f"No initialize response from {executable.name}")
    finally:
        proc.stdin.close()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)
            proc.wait(timeout=5)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bin", type=Path, help="Trusted absolute directory containing the pinned adapters")
    args = parser.parse_args()
    for adapter in ("claude-agent-acp", "codex-acp"):
        with tempfile.TemporaryDirectory() as scratch:
            initialize(args.bin.absolute() / adapter, scratch)
