"""Local contract checks using real Agent Custody and OpenExecution verifiers."""

import base64
import json
import os
import subprocess
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from agent_custody.verify import Trust, load_public_key, read_log, verify_bundle

from receipt import MODES, Recorder, custody_command, event_rows, load, parse, verify


EVENTS = list(event_rows(Path(__file__).with_name("events.jsonl")))


class Evidence(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name)
        self.out, self.trust = self.tmp / "run", self.tmp / "monitor.json"

    def issue(self, mode="combined", events=EVENTS):
        with Recorder(mode, self.out, self.trust) as recorder:
            for event in events:
                ack = recorder.append(event)
                if mode != "openexecution":
                    self.assertTrue((self.out / "receipts" / (ack["receipt"] + ".json")).is_file())
                self.assertFalse(self.trust.exists())

    def test_modes(self):
        for mode in MODES:
            with self.subTest(mode=mode):
                self.out, self.trust = self.tmp / mode, self.tmp / (mode + ".json")
                self.issue(mode)
                report = verify(self.out, self.trust, EVENTS)
                self.assertTrue(report["source_compared"])
                self.assertEqual(report["count"], 4)
                self.assertEqual(report["mode"], mode)
                self.assertEqual((self.out / "openexecution.json").exists(), mode != "custody")
                self.assertEqual((self.out / "receipts").is_dir(), mode != "openexecution")

    def test_commitments(self):
        original = [dict(EVENTS[0], private_metadata="DO_NOT_STORE", input="RAW_INPUT",
                         output="RAW_OUTPUT", status="error"), dict(EVENTS[1], status="failed")]
        self.issue(events=original)
        self.assertTrue(verify(self.out, self.trust, original)["verified"])
        for f in self.out.rglob("*"):
            if f.is_file():
                self.assertNotRegex(f.read_text(), r"RAW_INPUT|RAW_OUTPUT|DO_NOT_STORE|PRIVATE KEY")
        for field in ("input", "output", "actor", "tool", "private_metadata", "status"):
            changed = deepcopy(original)
            changed[0][field] = "failed"
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "source differs"):
                verify(self.out, self.trust, changed)

    def test_anchor_substitution_or_truncation(self):
        self.issue()
        original = load(self.trust)
        for bad in [{"run": "other"}, {"count": 3}, {"mode": "custody"},
                    {"openexecution": original["custody"]}, {"custody": original["openexecution"]}]:
            with self.subTest(change=list(bad)), self.assertRaises(ValueError):
                self.trust.write_text(json.dumps(original | bad))
                verify(self.out, self.trust)
        self.trust.write_text(json.dumps(original))
        rows = load(self.out / "index.json")
        for changed in (rows[:-1], rows[::-1], rows[:1] * len(rows)):
            (self.out / "index.json").write_text(json.dumps(changed))
            with self.assertRaises(ValueError):
                verify(self.out, self.trust)

    def test_oe_certificate_signature(self):
        self.issue("openexecution")
        path = self.out / "openexecution.json"
        data = load(path)
        data["certificate_signature"] = "00" * 64
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "OpenExecution SDK"):
            verify(self.out, self.trust)

    def test_custody_dsse_signature(self):
        self.issue("custody")
        receipt = next((self.out / "receipts").glob("*.json"))
        data = load(receipt)
        data["envelope"]["signatures"][0]["sig"] = base64.b64encode(bytes(64)).decode()
        receipt.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "Agent Custody"):
            verify(self.out, self.trust)

    def test_custody_log(self):
        self.issue("custody")
        path = self.out / "log.jsonl"
        path.write_text("".join(reversed(path.read_text().splitlines(keepends=True))))
        with self.assertRaisesRegex(ValueError, "Agent Custody"):
            verify(self.out, self.trust)

    def test_combined_cross_binding(self):
        self.issue()
        path = self.out / "openexecution.json"
        data = load(path)
        data["chain"]["events"][0]["payload"]["receipt_sha256"] = "0" * 64
        path.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, "chain event mismatch"):
            verify(self.out, self.trust)

    def test_no_trust_after_ambiguous_or_partial_input(self):
        with self.assertRaises(ValueError):
            parse('{"input":"first","input":"second"}')
        with self.assertRaisesRegex(ValueError, "duplicate event"):
            self.issue(events=[EVENTS[0], EVENTS[0]])
        self.assertFalse(self.trust.exists())

    def test_no_trust_after_runner_failure(self):
        with self.assertRaisesRegex(RuntimeError, "interrupted"):
            with Recorder("combined", self.out, self.trust) as signer:
                signer.append(EVENTS[0])
                raise RuntimeError("interrupted")
        self.assertFalse(self.trust.exists())

    def test_no_trust_after_signer_failure(self):
        with patch("receipt.subprocess.Popen", side_effect=OSError("offline")):
            with self.assertRaises(OSError):
                self.issue()
        self.assertFalse(self.trust.exists())

    def test_cedar_gate(self):
        self.out.mkdir()
        out = subprocess.check_output([*custody_command(self.out, str(self.tmp)), "policy"],
                                      env={"HOME": str(self.tmp), "PATH": os.environ["PATH"]}, text=True)
        public, report = map(parse, out.splitlines())
        self.assertEqual(report, {"calls": 1, "result": {"calls": 1}, "denied": True})
        trust = Trust(issuer=[load_public_key(public["public_key"])])
        log = read_log(self.out / "log.jsonl")
        receipts = list((self.out / "receipts").glob("*.json"))
        self.assertEqual(len(receipts), 2)
        for path in receipts:
            proof = verify_bundle(load(path), trust, log=log)
            self.assertTrue(proof.ok, proof.failing)


if __name__ == "__main__":
    unittest.main()
