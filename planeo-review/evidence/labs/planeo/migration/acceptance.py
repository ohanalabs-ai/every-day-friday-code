"""Offline acceptance checks for the migration pilot. Runs only the included synthetic project."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from review import clean_env, fixture, git


def require(test, detail):
    if not test:
        raise ValueError(detail)


def run(root, tools, graph):
    env = clean_env(root)
    script = Path(__file__).resolve().with_name("review.py")

    def invoke(*args, failure=None):
        result = subprocess.run([sys.executable, "-I", script, *args], env=env, capture_output=True,
                                cwd=root, timeout=180, text=True)
        if failure:
            require(result.returncode != 0 and failure in result.stderr, f"Expected refusal with {failure}")
        else:
            require(result.returncode == 0, result.stderr)

    bundle = root / "review"
    pin = root / "trusted.pem"
    invoke("demo", "--tools", tools, "--out", bundle, *(["--graph"] if graph else []))
    # Trust-on-first-use only for the fresh bundle we just created locally.
    shutil.copyfile(bundle / "signer.pub", pin)
    report = json.loads((bundle / "report.json").read_bytes())
    verify = ["verify", "--bundle", bundle]
    invoke(*verify, "--trust", pin, "--expected-commit", report["commit"])
    if graph:
        data = json.loads((bundle / "impact.json").read_bytes())["comparison"]
        require(len(data["ripwire"]["impact"]) == 3 and len(data["graphify"]["calls"]) == 3,
                "Missing native graph evidence")
    print("PASS pinned scanner, three-hop impact and ML-DSA-65 signature")
    invoke(*verify, "--trust", bundle / "signer.pub", failure="independent public key")
    invoke(*verify, "--trust", pin, "--expected-commit", report["base"], failure="different commit")
    other = root / "other"
    invoke("demo", "--tools", tools, "--out", other)
    invoke(*verify, "--trust", other / "signer.pub", failure="Signature rejected")
    print("PASS rejected bundled trust, wrong commit and independent wrong signer")

    for filename in ["report.sig", "report.json", "plan.md", "impact.json", "events.jsonl", "signer.pub"]:
        file = bundle / filename
        original = file.read_bytes()
        file.write_bytes(original + b" ")
        invoke(*verify, "--trust", pin, failure="Signature rejected" if filename.startswith("report.")
               else "digest mismatch")
        file.write_bytes(original)
    print("PASS independently rejected changes to all six bundle files")

    repo = root / "example"
    _, head = fixture(repo, env)
    (repo / "symlink.py").symlink_to(root / "outside.py")
    (root / "outside.py").write_text('algorithm = "RS256"\n')
    (repo / ".pqcignore").write_text("signer.py\n")
    (repo / ".env").write_text("PRIVATE=EXAMPLE_ONLY\n")
    (repo / "unexpected.py").write_text("import pathlib\npathlib.Path('BAD').touch()\nraise RuntimeError()\n")
    git(repo, env, "add", ".")
    git(repo, env, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "-qm", "Boundaries")
    tip = git(repo, env, "rev-parse", "HEAD").decode().strip()
    (repo / "signer.py").write_text("uncommitted_change = True\n")
    scan = ["scan", "--repo", repo, "--commit", tip, "--base", head]
    invoke(*scan, "--tools", tools, "--out", root / "checked")
    text = (root / "checked/report.json").read_text()
    data = json.loads(text)
    exclusions = data["snapshots"][tip]["excluded"]
    require(exclusions == {"links_or_submodules": 1, "sensitive_names_or_ignore_files": 2}, "Wrong exclusions")
    require(data["inventory"]["candidates"] == report["inventory"]["candidates"], "Wrong commit or ignored finding")
    require("RS256" not in text and "EXAMPLE_ONLY" not in text and not (repo / "BAD").exists(),
            "Unexpected source or side effect")
    invoke(*scan, "--tools", tools, "--out", repo / "bad", failure="outside the target repo")
    invoke(*scan, "--commit", "HEAD", "--tools", tools, "--out", root / "bad", failure="full lowercase")
    unsafe = root / "unsafe"
    unsafe.mkdir()
    (unsafe / "pqc_scan.py").write_text("raise RuntimeError()\n")
    invoke(*scan, "--tools", unsafe, "--out", root / "bad", failure="digest mismatch")
    print("PASS committed snapshot, no snippets, ignore-file and symlink boundaries, tool pin")


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", required=True, type=Path)
    parser.add_argument("--graph", action="store_true")
    opts = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="planeo-pq-test-") as path:
        run(Path(path), opts.tools.resolve(), opts.graph)
