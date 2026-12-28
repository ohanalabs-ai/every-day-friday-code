import json
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from execute import execute
from remote import handle
from staff import ROOT, METHODS, plan, infer, roster


def sample(name):
    return json.loads((ROOT/"cases"/(name+".json")).read_text())


class TestMethods(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.job = sample("vote")

    def run_case(self, job, method, confirm=False, transport="fixture"):
        arg = SimpleNamespace(confirm=confirm, transport=transport, sign="off",
                              out=self.base/(job["ticket"]+"-"+method))
        result = execute(job, plan(job, method), arg)
        rows = list(map(json.loads, (arg.out/"events.jsonl").read_text().splitlines()))
        self.assertEqual(result["status"], "awaiting_human")
        self.assertEqual(result["events"], len(rows))
        self.assertEqual(rows[-1]["output"]["authorized_to_merge"], False)
        self.assertTrue(all(r["actor"].startswith(job["crew"]+"/") for r in rows))
        return rows

    def test_processes(self):
        markers = {"debate":"adjudicate", "critique":"revise", "approval":"acknowledge", "single":"solo",
                   "network":"peer", "router":"route", "auto":"checkpoint", "supervisor":"checkpoint"}
        for job in [self.job, sample("shop")]:
            for method in METHODS:
                with self.subTest(ticket=job["ticket"], method=method):
                    trace = self.run_case(job, method, method == "approval")
                    tools = [r["tool"] for r in trace]
                    if method == "auto" and job["ticket"] == "SHOP-42":
                        self.assertEqual(trace[0]["method"], "parallel")
                    elif method in markers:
                        self.assertIn(markers[method], tools)
                    if method != "single" and job == self.job:
                        self.assertLess(tools.index("review-provenance"), tools.index("review-trace"))
                        self.assertLess(tools.index("review-observed"), tools.index("review-trace"))
                    if method == "fixed" and job["ticket"] == "SHOP-42":
                        self.assertIn("scope", tools)

    def test_routing(self):
        self.assertEqual(plan(self.job,"auto")["levels"], [["observed","provenance"],["trace"]])
        self.assertEqual(plan(sample("shop"),"auto")["seats"], ["k8s","docker"])
        self.assertEqual(plan(sample("small"),"auto")["method"], "single")
        job = infer("Dockerfile and CODEOWNERS", "demo-website","VOTE-18")
        result = plan(job,"auto")
        self.assertEqual(result["seats"], ["github","docker"])
        self.assertEqual(result["method"], "parallel")

    def test_history_and_ties(self):
        self.assertEqual(plan(sample("small"), "auto", sample("history"))["state"], "blocked")
        catalog = roster()
        catalog["docker"]["tags"].append("ownership")
        with patch("staff.roster", return_value=catalog):
            self.assertEqual(plan(sample("small"), "auto")["state"], "blocked")
            decision = plan(sample("small"), "parallel", sample("history"))
            self.assertEqual(decision["seats"], ["docker"])
        with self.assertRaises(ValueError):
            plan(sample("small"), "auto", {"demo-website":{"github":{"ownership":[7,2]}}})

    def test_gaps_never_promote(self):
        for method in METHODS:
            choice = plan(sample("gap"), method)
            self.assertEqual(choice["state"], "blocked")
            self.assertEqual(choice["missing_roles"][0]["draft"]["tools"], [])
            with self.assertRaises(ValueError):
                self.run_case(sample("gap"), method, True)

    def test_cycles_and_duplicates(self):
        for after in [["trace"], ["unknown"], ["provenance","provenance"]]:
            self.job["tasks"][0]["after"] = after
            with self.assertRaises(ValueError):
                plan(self.job, "parallel")

    def test_context(self):
        for method in ["sequence","handoff","supervisor"]:
            rows = self.run_case(self.job, method)
            prior = {r["tool"]:r["input"]["prior_untrusted"] for r in rows if r["tool"].startswith("review-")}
            self.assertEqual("observed" in prior["review-provenance"], method == "handoff")
            self.assertEqual("supervisor/checkpoint" in prior["review-trace"], method == "supervisor")

    def test_approval_and_transport(self):
        with self.assertRaises(ValueError):
            self.run_case(self.job, "approval")
        for transport in ["kind","gateway"]:
            with self.assertRaises(ValueError):
                self.run_case(self.job, "parallel", False, transport)
        with self.assertRaises(ValueError):
            self.run_case(sample("small"), "parallel", True, "kind")
        self.assertFalse(list(self.base.iterdir()))

    def test_feedback(self):
        from feedback import aggregate
        row = dict(crew="demo-website",ticket="VOTE-18",owner="github",need="ownership",
                   passed=False,evidence_sha256="0"*64,reviewer="tester")
        h = aggregate([row])
        self.assertEqual(h, {"demo-website":{"github":{"ownership":[0,1]}}})
        self.assertEqual(plan(sample("small"),"auto",h)["state"],"blocked")
        with self.assertRaises(ValueError):
            aggregate([row,row])
        with self.assertRaises(ValueError):
            aggregate([dict(row,owner="docker")])

    def test_pr_draft(self):
        from change import draft
        params = ("PR-1", "demo-website", "a"*40, "b"*40)
        j = draft(b"CODEOWNERS\x00app/Dockerfile\x00", *params)
        self.assertEqual(plan(j, "auto")["seats"], ["docker", "github"])
        self.assertEqual(plan(j, "auto")["levels"][-1], ["trace"])
        j = draft(b"unexpected.xyz\x00", *params)
        self.assertEqual(plan(j,"auto")["state"], "blocked")
        with self.assertRaises(ValueError):
            draft(b"path", *params)

    def test_remote_scope(self):
        cfg = SimpleNamespace(job=self.job, state=self.base/"state", trust_dir=self.base/"trust",
                              transport="fixture", sign="off", confirm=False)
        schema = handle({"method":"tools/list"}, cfg)["tools"][0]["inputSchema"]
        self.assertEqual(schema["properties"]["ticket"]["enum"], ["VOTE-18"])
        msg = {"method":"tools/call","params":{"name":"review_ticket"}}
        valid = {"method":"auto", "ticket":"VOTE-18"}
        for bad in [{"ticket":"SHOP-42"},{"target":"elsewhere"},{"method":"arbitrary"},{"method":"approval"}]:
            msg["params"]["arguments"] = {**valid, **bad}
            with self.assertRaises(ValueError):
                handle(msg, cfg)
        self.assertFalse(cfg.state.exists())
        msg["params"]["arguments"] = valid
        resp = handle(msg,cfg)["structuredContent"]
        self.assertEqual(set(resp), {"ticket","run","transport","status","summary","signed"})
        self.assertFalse(resp["signed"])
        self.assertEqual(resp["status"], "awaiting_human")


if __name__ == "__main__":
    unittest.main()
