"""Review a commit's cryptographic migration needs and sign the evidence with ML-DSA-65."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.mldsa import MLDSA65PrivateKey, MLDSA65PublicKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat, load_pem_public_key

sys.path.insert(0, str(Path(__file__).resolve().parent))
from impact import compare_fixture, impact
from prepare import check, REV, SCAN

ARTIFACTS = ("plan.md", "impact.json", "events.jsonl")
EXCLUDE = {".git", ".pqcignore", ".npmrc", ".pypirc", ".netrc", ".aws", ".ssh", ".gnupg",
           "id_rsa", "id_ed25519", "credentials", "credentials.json", "secrets.json"}
LIMIT = 384 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def clean_env(root):
    private = root / "home"
    private.mkdir()
    return {"HOME": str(private), "PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin",
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull, "GIT_TERMINAL_PROMPT": "0",
            "GIT_NO_REPLACE_OBJECTS": "1", "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1",
            "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "core.fsmonitor", "GIT_CONFIG_VALUE_0": "false"}


def git(repo, env, *args, data=None):
    return subprocess.run(["git", *args], cwd=repo, env=env, input=data, timeout=120,
                          capture_output=True, check=True).stdout


def fixture(repo, env):
    repo.mkdir()
    fixed = dict(env, GIT_AUTHOR_DATE="2026-01-01T00:00:00Z", GIT_COMMITTER_DATE="2026-01-01T00:00:00Z")
    git(repo, fixed, "init", "--quiet", "-b", "main")
    (repo / "checkout.py").write_text("from signer import sign_invoice\n\ndef checkout(order):\n    return sign_invoice(order)\n")
    (repo / "routes.py").write_text('from checkout import checkout\n\ndef submit_order():\n    return checkout("test")\n')
    (repo / "test_order.py").write_text("from routes import submit_order\n\ndef test_submit():\n    assert submit_order()\n")
    commits = []
    for algorithm in ("pending", "RS256"):
        (repo / "signer.py").write_text('def sign_invoice(value):\n    return {"alg": "' + algorithm + '", "input": value}\n')
        git(repo, fixed, "add", ".")
        git(repo, fixed, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
            "commit", "--quiet", "-m", algorithm)
        commits.append(git(repo, fixed, "rev-parse", "HEAD").decode().strip())
    return commits


def snapshot(repo, revision, dest, env):
    if not re.fullmatch(r"(?:[a-f0-9]{40}|[a-f0-9]{64})", revision):
        raise ValueError("Supply a full lowercase Git commit ID")
    if git(repo, env, "cat-file", "-t", revision) != b"commit\n":
        raise ValueError("Expected a commit object")
    entries = git(repo, env, "ls-tree", "-lrz", revision).rstrip(b"\0").split(b"\0")
    dest.mkdir()
    if len(entries) > 50000:
        raise ValueError("Snapshot exceeds 50,000 entries. Review in a larger isolated environment.")
    skipped, blobs = Counter(), []
    total = 0
    for entry in filter(None, entries):
        meta, raw = entry.split(b"\t", 1)
        mode, _, oid, size = meta.split()
        if mode not in (b"100644", b"100755"):
            skipped["links_or_submodules"] += 1
            continue
        name = raw.decode("utf-8")
        parts = name.lower().split("/")
        if not name.isprintable() or "\\" in name or any(p in ("", ".", "..") for p in parts):
            raise ValueError("Unsafe Git path")
        if any(p in EXCLUDE or p.startswith(".env") for p in parts) or parts[-1].endswith(
                (".key", ".p12", ".pem", ".pfx", ".jks", ".keystore", ".kubeconfig")):
            skipped["sensitive_names_or_ignore_files"] += 1
            continue
        if int(size) > 1_500_000:
            skipped["large"] += 1
            continue
        total += int(size)
        if total > LIMIT:
            raise ValueError("Snapshot exceeds 384 MiB. Use a bounded isolated review.")
        blobs.append((oid, int(size), dest / name))
    # Read by object ID. No checkout, attribute filters, repo hooks, submodules or target code.
    for i in range(0, len(blobs), 32):
        chunk = blobs[i:i + 32]
        data = git(repo, env, "cat-file", "--batch", data=b"".join(oid + b"\n" for oid, _, _ in chunk))
        at = 0
        for oid, size, path in chunk:
            line_end = data.index(b"\n", at)
            if data[at:line_end].split() != [oid, b"blob", str(size).encode()]:
                raise ValueError("Unexpected Git object response")
            at = line_end + size + 2
            body = data[line_end + 1:at - 1]
            if body.startswith(b"version https://git-lfs.github.com/spec/v1"):
                skipped["lfs"] += 1
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as target:
                target.write(body)
    return {"tree": git(repo, env, "rev-parse", revision + "^{tree}").decode().strip(),
            "entries": len(blobs) + sum(skipped.values()) - skipped["lfs"], "excluded": dict(skipped)}


def inventory(path, tools, env):
    scanner = tools / "pqc_scan.py"
    check(scanner.read_bytes(), SCAN)
    result = subprocess.run([sys.executable, "-I", scanner, path, "--format", "json",
                             "--ignore-file", os.devnull, "--include-tests", "--include-vendor"],
                            env=env, cwd=env["HOME"], text=True, capture_output=True, timeout=320, check=True)
    data = json.loads(result.stdout)
    # Never return snippets, command output, remote URLs, checkout paths or source contents.
    findings = [{k: f[k] for k in ("rule", "category", "path", "line", "severity")}
                for f in data["findings"]]
    for i, row in enumerate(findings, 1):
        row["index"] = i
        row["owner"] = next((owner for cats, owner, _ in ACTIONS if row["category"] in cats), "Application owner")
    return {"revision": REV, "scanner_sha256": SCAN, "stats": data["stats"],
            "counts": data["summary"], "candidates": findings}


ACTIONS = [
    ({"secret"}, "Security", "Privately triage potential key material. Use approved rotation procedures."),
    ({"key-transport", "kms"}, "Data owner", "Classify retention. Plan KMS envelope migration and verify old-data reads."),
    ({"key-exchange", "tls-config", "ssh-config", "protocol"}, "Platform",
     "Inventory peers. Pilot provider-supported hybrid ML-KEM negotiation in staging and record fallback."),
    ({"signature", "pki"}, "Identity",
     "Inventory signers and verifiers. Test ML-DSA interoperability, size limits and staged dual verification."),
    ({"pq", "pq-prestandard", "library", "dependency"}, "Dependencies",
     "Confirm standards, provider support, reviewed versions and actual negotiated algorithms."),
]


def plan(report):
    found = report["inventory"]["candidates"]
    lines = ["# Review plan", "", "The signed report binds this plan to commit `" + report["commit"] + "`.",
             "Static candidates require owner review. No repository is certified by this run.", "",
             "1. Confirm the authorized commit, data retention, exclusions and unscanned runtime configuration.",
             "2. Review these assignments against the numbered candidates in `report.json`."]
    for _, owner, action in ACTIONS + [(set(), "Application owner",
                                                "Review remaining library, randomness, hash and cipher uses in context.")]:
        indexes = [f["index"] for f in found if f["owner"] == owner]
        if indexes:
            noun = "candidate" if len(indexes) == 1 else "candidates"
            lines.append(f"   - **{owner}** ({len(indexes)} {noun}, starting at #{indexes[0]}). {action}")
    if not found:
        lines.append("   - No matches in scanned content. Manually check dependencies, binary clients and infrastructure.")
    lines += ["3. Review `impact.json` for affected callers and missing language coverage. Add compatibility tests.",
              "4. Pilot one reversible change on a branch. Exercise existing formats, rejection cases and rollback.",
              "5. Compare inventories and deployment evidence. A human owner approves exceptions and any rollout.", ""]
    return "\n".join(lines).encode()


def verify(directory, trust, expected):
    names = ARTIFACTS + ("report.json", "report.sig", "signer.pub")
    if any((directory / name).is_symlink() or not (directory / name).is_file() for name in names):
        raise ValueError("Expected a regular file for every signed artifact")
    if directory.resolve() in trust.resolve().parents or trust.samefile(directory / "signer.pub"):
        raise ValueError("Supply an independent public key obtained through an authenticated channel")
    pinned = trust.read_bytes()
    key = load_pem_public_key(pinned)
    if not isinstance(key, MLDSA65PublicKey):
        raise ValueError("Expected an ML-DSA-65 public key")
    content = (directory / "report.json").read_bytes()
    key.verify((directory / "report.sig").read_bytes(), content)
    report = json.loads(content)
    if expected and report["commit"] != expected:
        raise ValueError("Signed report is for a different commit")
    if report["format"] != "planeo-migration-v1" or set(report["artifacts"]) != set(ARTIFACTS):
        raise ValueError("Unexpected report format")
    check(pinned, report["key_id"])
    check((directory / "signer.pub").read_bytes(), report["key_id"])
    for name in ARTIFACTS:
        check((directory / name).read_bytes(), report["artifacts"][name])
    print("Verified ML-DSA-65 signature and artifact digests for", report["commit"])


def run(args, root):
    env = clean_env(root)
    if args.command == "demo":
        args.repo = root / "fixture"
        args.base, args.commit = fixture(args.repo, env)
    repo = args.repo.resolve()
    if Path(git(repo, env, "rev-parse", "--show-toplevel").decode().rstrip("\n")).resolve() != repo:
        raise ValueError("Use the checkout root")
    if repo in args.out.resolve().parents or repo == args.out.resolve():
        raise ValueError("The output directory must be outside the target repo")
    if repo in args.tools.resolve().parents or repo == args.tools.resolve():
        raise ValueError("The trusted tools must be outside the target repo")
    source = root / "source"
    report = {"format": "planeo-migration-v1", "assessment": "manual_review_required",
              "commit": args.commit, "base": args.base, "fixture": args.command == "demo",
              "signature": "ML-DSA-65", "snapshots": {args.commit: snapshot(repo, args.commit, source, env)}}
    paths, changed = [(args.commit, source)], []
    if args.base:
        report["snapshots"][args.base] = snapshot(repo, args.base, root / "base", env)
        paths.append((args.base, root / "base"))
        raw = git(repo, env, "diff-tree", "--no-ext-diff", "--no-textconv", "--no-renames", "-r", "-z",
                  "--name-only", args.base, args.commit)
        changed = sorted(s.decode() for s in raw.split(b"\0") if s)
    report["inventory"] = inventory(source, args.tools.resolve(), env)
    if args.base:
        previous = inventory(root / "base", args.tools.resolve(), env)
        def counts(result):
            return Counter((f["path"], f["rule"]) for f in result["candidates"])
        before, after = counts(previous), counts(report["inventory"])
        report["candidate_delta"] = {
            "base_stats": previous["stats"], "base_counts": previous["counts"],
            "by_path_rule": [{"path": p, "rule": r, "net": after[p, r] - before[p, r]}
                             for p, r in sorted(set(before) | set(after)) if before[p, r] != after[p, r]],
        }
    graph = impact(changed, paths)
    if args.command == "demo":
        if not any(row["net"] == 1 and row["path"] == "signer.py"
                   for row in report["candidate_delta"]["by_path_rule"]):
            raise ValueError("Expected a new signature candidate in the fixture")
        if not any(f["path"] == "signer.py" and f["line"] == 2 and f["category"] == "signature"
                   for f in report["inventory"]["candidates"]):
            raise ValueError("Missing signature candidate in the fixture")
        if [f["path"] for f in graph["affected"]] != ["checkout.py", "routes.py", "test_order.py"]:
            raise ValueError("Missing import chain in the fixture")
    if args.command == "demo" and args.graph:
        graph["comparison"] = compare_fixture(source, args.tools.resolve(), env)
    products = {"impact.json": encode(graph), "plan.md": plan(report)}
    events = []
    for tool, output in (("quantum-safe", {"counts": report["inventory"]["counts"],
                                          "inventory_sha256": digest(encode(report["inventory"]))}),
                         ("impact", {"sha256": digest(products["impact.json"])}),
                         ("plan", {"sha256": digest(products["plan.md"])})):
        events.append(encode({"id": args.commit + "-" + tool, "actor": "migration-reviewer", "tool": tool,
                              "input": {"commit": args.commit, "base": args.base}, "output": output}))
    products["events.jsonl"] = b"".join(events)
    report["artifacts"] = {k: digest(v) for k, v in products.items()}
    signer = MLDSA65PrivateKey.generate()
    pub = products["signer.pub"] = signer.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    report["key_id"] = digest(pub)
    payload = products["report.json"] = encode(report)
    products["report.sig"] = signer.sign(payload)
    signer.public_key().verify(products["report.sig"], payload)
    args.out.mkdir(parents=True)
    for filename, content in products.items():
        (args.out / filename).write_bytes(content)
    print("Signed", report["commit"], report["inventory"]["counts"])
    print("Public key PEM SHA-256", report["key_id"])
    print("Manual review required. See", args.out / "plan.md")


def main():
    os.umask(0o077)
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    for name in ("scan", "demo"):
        parser = sub.add_parser(name)
        parser.add_argument("--out", type=Path, required=True)
        parser.add_argument("--tools", type=Path, required=True)
        if name == "demo":
            parser.add_argument("--graph", action="store_true")
        else:
            parser.add_argument("--repo", type=Path, required=True)
            parser.add_argument("--commit", required=True)
            parser.add_argument("--base")
    parser = sub.add_parser("verify")
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--trust", type=Path, required=True)
    parser.add_argument("--expected-commit", help="Require the authenticated report to cover this full SHA")
    args = cli.parse_args()
    if args.command == "verify":
        verify(args.bundle, args.trust, args.expected_commit)
    else:
        with tempfile.TemporaryDirectory(prefix="planeo-pq-") as directory:
            run(args, Path(directory).resolve())


if __name__ == "__main__":
    try:
        main()
    except InvalidSignature:
        sys.exit("Signature rejected")
    except (ValueError, OSError, subprocess.SubprocessError, KeyError) as error:
        sys.exit(f"Review failed ({type(error).__name__}): {error}")
