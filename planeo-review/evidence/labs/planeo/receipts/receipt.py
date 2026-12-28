"""Offline experiment using Agent Custody receipts and OpenExecution manual chains."""

import argparse
import base64
import hashlib
import json
import os
import subprocess
import sys
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from uuid import UUID, uuid4

import rfc8785
from agent_custody.verify import Trust, load_public_key, read_log, verify_bundle
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from openexecution_verify import OpenExecutionVerifier

MODES = ("custody", "openexecution", "combined")
PROFILE = "planeo-lab/1"
OE = OpenExecutionVerifier()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def unique(pairs):
    data = dict(pairs)
    require(len(data) == len(pairs), "duplicate JSON key")
    return data


def parse(text):
    return json.loads(text, object_pairs_hook=unique)


def load(path):
    require(not path.is_symlink() and path.is_file(), "missing or indirect file")
    return parse(path.read_bytes())


def save(path, value):
    with path.open("xb") as f:
        f.write(rfc8785.dumps(value) + b"\n")


def digest(value):
    return hashlib.sha256(rfc8785.dumps(value)).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def commit(event, run, seq):
    require(isinstance(event, dict), "expected one object per event")
    fields = {"id": event["id"], "actor": event["actor"], "tool": event.get("tool", "crew.step")}
    for label in fields.values():
        require(isinstance(label, str) and label.strip() and label.isprintable()
                and len(label) <= 160, "invalid public label")
    status = event.get("status", "executed")
    if status == "ok":
        status = "executed"
    require(status in ("executed", "failed", "denied", "error"), "unknown status")
    return dict(fields, run=run, seq=seq, status=status, profile=PROFILE,
                input_sha256=digest(event["input"]), output_sha256=digest(event["output"]),
                event_sha256=digest(event))


def chain_event(entry, previous):
    claim = entry["claim"]
    attributes = dict(seq=claim["seq"], actor_id=claim["actor"], payload=entry, prev_hash=previous,
                      event_type="tool_completed" if claim["status"] == "executed" else "tool_failed")
    event_hash = digest(dict(attributes, timestamp=entry["at"]))
    return dict(attributes, created_at=entry["at"], event_hash=event_hash)


def certificate(run, events, resolved):
    summaries = [dict(seq=e["seq"], event_type=e["event_type"], actor_id=e["actor_id"],
                      sentiment="positive" if e["event_type"] == "tool_completed" else "negative")
                 for e in events]
    return dict(version="1.0", chain_id=run, chain_type="manual", origin_type="manual",
                origin_id=run, artifact_type="execution_evidence", artifact_ref=run,
                artifact_title="Planeo claimed execution log", event_count=len(events),
                chain_hash=OE.compute_chain_hash([e["event_hash"] for e in events]), events=summaries,
                chain_created_at=events[0]["created_at"], chain_resolved_at=resolved, issued_at=resolved)


def custody_command(out, scratch):
    return ["node", str(Path(__file__).with_name("custody.mjs")), sys.prefix, str(out), scratch]


def verify_custody(out, anchor, rows):
    trust = Trust(issuer=[load_public_key(anchor["custody"])])
    root = out / "receipts"
    require(root.is_dir() and not root.is_symlink(), "missing receipts")
    names = {p.name for p in root.iterdir()}
    log_file = out / "log.jsonl"
    require(log_file.is_file() and not log_file.is_symlink(), "missing log")
    log = read_log(str(log_file))
    require(len(names) == len(rows) == len(log), "receipt or log count mismatch")
    for i, row in enumerate(rows):
        rid = row["receipt"]
        require(str(UUID(rid)) == rid and rid + ".json" in names, "unknown receipt")
        bundle = load(root / (rid + ".json"))
        require(set(bundle) == {"envelope", "treeHead", "inclusion"}, "unexpected receipt structure")
        report = verify_bundle(bundle, trust, log=log)
        require(report.ok, f"Agent Custody verification failed at {i + 1}")
        p = parse(base64.b64decode(bundle["envelope"]["payload"], validate=True))["predicate"]
        claim = row["claim"]
        require(bundle["inclusion"]["leafIndex"] == i and bundle["inclusion"]["treeSize"] == i + 1,
                "receipt order mismatch")
        require(p["receiptId"] == rid and p["agent"]["id"] == claim["actor"]
                and p["tool"]["name"] == claim["tool"] and p["session"]["id"] == anchor["run"]
                and p["session"]["toolUseId"] == claim["id"], "receipt identity mismatch")
        require(p["execution"]["status"] == claim["status"] and
                digest(p["request"]["args"]) == digest(claim), "receipt content mismatch")
        if claim["status"] in ("executed", "failed"):
            require(p["execution"]["result"] == {"sha256": claim["output_sha256"]},
                    "output commitment mismatch")
        require(row == dict(claim=claim, at=p["timestamp"], receipt=rid, receipt_sha256=digest(bundle)),
                "receipt reference mismatch")


def verify_oe(out, anchor, rows):
    bundle = load(out / "openexecution.json")
    require(bundle["public_key"] == anchor["openexecution"], "certificate key mismatch")
    require(set(bundle) == {"certificate", "certificate_signature", "chain", "public_key"},
            "unexpected certificate fields")
    events = []
    for row in rows:
        previous = events[-1]["event_hash"] if events else "0" * 64
        events.append(chain_event(row, previous))
    expected = certificate(anchor["run"], events, bundle["certificate"]["issued_at"])
    require(bundle["chain"] == {"events": events, "hash_algorithm": "sha256",
                                "signature_algorithm": "ed25519"}, "chain event mismatch")
    require(bundle["certificate"] == expected, "certificate summaries or final digest mismatch")
    require(OE.verify_bundle(bundle)["valid"], "OpenExecution SDK verification failed")


def verify(bundle, trust, events=None):
    out, trust = Path(bundle), Path(trust)
    require(not trust.resolve().is_relative_to(out.resolve()), "trust must be external")
    anchor = load(trust)
    mode = anchor["mode"]
    require(mode in MODES and anchor["profile"] == PROFILE, "unknown trust profile")
    rows = load(out / "index.json")
    require(isinstance(rows, list) and len(rows) == anchor["count"] > 0, "wrong event count")
    expected = {"index.json"}
    if mode != "openexecution":
        expected.update(["log.jsonl", "receipts"])
        verify_custody(out, anchor, rows)
    if mode != "custody":
        expected.add("openexecution.json")
        verify_oe(out, anchor, rows)
    require({p.name for p in out.iterdir()} == expected, "unexpected bundle file")
    seen = set()
    if events is not None:
        events = list(events)
        require(len(events) == len(rows), "source count mismatch")
    for seq, row in enumerate(rows, 1):
        claim = row["claim"]
        require(claim["profile"] == PROFILE and claim["run"] == anchor["run"]
                and claim["seq"] == seq and claim["id"] not in seen, "unexpected sequence or run")
        seen.add(claim["id"])
        if events is not None:
            require(digest(claim) == digest(commit(events[seq - 1], anchor["run"], seq)),
                    f"source differs at event {seq}")
    return {"verified": True, "mode": mode, "count": len(rows), "run": anchor["run"],
            "source_compared": events is not None}


class Recorder:
    """An error must end the run. Only a successful context exit finalizes a trust file."""

    def __init__(self, mode, out, trust):
        require(mode in MODES, "unknown mode")
        self.out, self.trust = Path(out).absolute(), Path(trust).absolute()
        self.anchor = dict(run=str(uuid4()), profile=PROFILE, mode=mode)
        self.custody = None
        self.key = None
        self.rows, self.ids = [], set()
        self.lock, self.stack = Lock(), ExitStack()
        self.active = False

    def __enter__(self):
        require(not self.trust.resolve().is_relative_to(self.out.resolve()), "trust must be external")
        require(not self.trust.exists() and not self.trust.is_symlink(), "choose a new trust file")
        require(self.trust.parent.is_dir(), "create the external trust directory first")
        self.out.mkdir(mode=0o700)
        try:
            if self.anchor["mode"] != "openexecution":
                scratch = self.stack.enter_context(TemporaryDirectory())
                self.custody = subprocess.Popen(
                    custody_command(self.out, scratch), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    env={"PATH": os.environ["PATH"], "HOME": scratch}, text=True, encoding="utf-8")
                self.stack.callback(self.close_custody)
                self.anchor["custody"] = parse(self.custody.stdout.readline())["public_key"]
            if self.anchor["mode"] != "custody":
                self.key = Ed25519PrivateKey.generate()
                self.anchor["openexecution"] = self.key.public_key().public_bytes(
                    Encoding.PEM, PublicFormat.SubjectPublicKeyInfo).decode()
            self.active = True
            return self
        except BaseException:
            self.stack.close()
            raise

    def close_custody(self):
        with self.custody as p:
            p.stdin.close()
            require(p.wait() == 0, "Agent Custody signer stopped with an error")

    def append(self, event):
        with self.lock:
            require(self.active, "recorder inactive")
            self.active = False
            claim = commit(event, self.anchor["run"], len(self.rows) + 1)
            require(claim["id"] not in self.ids, "duplicate event id")
            self.ids.add(claim["id"])
            row = dict(claim=claim, at=now())
            if self.custody:
                print(json.dumps(claim), file=self.custody.stdin, flush=True)
                rid = parse(self.custody.stdout.readline())["receipt"]
                require(str(UUID(rid)) == rid, "invalid receipt id")
                bundle = load(self.out / "receipts" / (rid + ".json"))
                predicate = parse(base64.b64decode(bundle["envelope"]["payload"]))["predicate"]
                require(digest(predicate["request"]["args"]) == digest(claim), "signer returned wrong event")
                row.update(receipt=rid, receipt_sha256=digest(bundle), at=predicate["timestamp"])
            self.rows.append(row)
            self.active = True
            return dict(seq=claim["seq"], receipt=row.get("receipt"))

    def __exit__(self, kind, value, tb):
        with self.lock:
            self.stack.close()
            if kind is not None:
                self.active = False
                return
            require(self.active and self.rows, "empty or failed run")
            self.active = False
            save(self.out / "index.json", self.rows)
            if self.key:
                events = []
                for row in self.rows:
                    events.append(chain_event(row, events[-1]["event_hash"] if events else "0" * 64))
                cert = certificate(self.anchor["run"], events, now())
                signature = self.key.sign(rfc8785.dumps(cert)).hex()
                self.key = None
                save(self.out / "openexecution.json", {
                    "certificate": cert, "certificate_signature": signature,
                    "public_key": self.anchor["openexecution"],
                    "chain": {"hash_algorithm": "sha256", "signature_algorithm": "ed25519", "events": events}})
            self.anchor["count"] = len(self.rows)
            with TemporaryDirectory(dir=self.trust.parent) as scratch:
                candidate = Path(scratch) / "trust.json"
                save(candidate, self.anchor)
                verify(self.out, candidate)
                os.link(candidate, self.trust)


def event_rows(name):
    if name == "-":
        for line in sys.stdin:
            yield parse(line)
    else:
        with open(name, encoding="utf-8") as f:
            for line in f:
                yield parse(line)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="op", required=True)
    start = commands.add_parser("record")
    start.add_argument("--mode", choices=MODES, required=True)
    start.add_argument("--out", required=True)
    start.add_argument("--events", required=True, help="JSONL file or - for stdin")
    check = commands.add_parser("verify")
    check.add_argument("--bundle", required=True)
    check.add_argument("--events", help="Compare each commitment to the source JSONL")
    for cmd in (start, check):
        cmd.add_argument("--trust", required=True)
    args = parser.parse_args()
    if args.op == "record":
        with Recorder(args.mode, args.out, args.trust) as recorder:
            for event in event_rows(args.events):
                print(json.dumps(recorder.append(event)), flush=True)
    else:
        print(json.dumps(verify(args.bundle, args.trust, event_rows(args.events) if args.events else None)))


if __name__ == "__main__":
    os.umask(0o077)
    try:
        main()
    except Exception as exc:
        sys.exit(f"Receipt operation failed ({type(exc).__name__}): {exc}")
