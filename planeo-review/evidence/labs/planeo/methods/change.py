"""Draft a capability map from NUL-delimited paths. No repository code, model, network or shell."""
import argparse
from collections import Counter
import json
from pathlib import PurePosixPath
import re
import sys

from staff import CREWS, plan, require


def classify(name):
    path = PurePosixPath(name)
    if path.name == "CODEOWNERS":
        return "ownership"
    if path.parts[:2] == (".github", "workflows") and path.suffix in {".yaml",".yml"}:
        return "workflow"
    if path.name in ("Dockerfile", "Containerfile") or path.name.startswith("Dockerfile."):
        return "image"
    if path.name in {"deployment.yaml","deployment.yml"}:
        return "readiness"
    if path.name in {"service.yaml","service.yml"}:
        return "service"
    if path.suffix.lower() in {".md",".rst"}:
        return "documentation"
    if path.suffix in {".sh",".bash"}:
        return "shell"
    if path.suffix in {".py",".go",".rs",".js",".ts",".tsx"}:
        return {".py":"python", ".go":"go", ".rs":"rust", ".js":"javascript",
                ".ts":"typescript", ".tsx":"typescript"}[path.suffix]
    return "unclassified"


def draft(raw, ticket, crew, base, head):
    require(0 < len(raw) <= 1048576 and raw.endswith(b"\x00"), "supply a nonempty git -z list under 1 MiB")
    require(len(base) == len(head) and base != head and
            all(re.fullmatch("[0-9a-f]{40}|[0-9a-f]{64}", sha) for sha in (base,head)), "full commit IDs required")
    names = raw[:-1].decode("utf-8").split("\x00")
    require(0 < len(names) <= 1000 and all(n and n.isprintable() and not n.startswith("/")
                                         and ".." not in n.split("/") for n in names), "inspect paths or split change")
    counts = Counter(classify(n) for n in names)
    tasks = [dict(id="inspect-"+tag, need=tag, after=[],
                  brief=f"Check {num} changed path(s) for {tag} between {base} and {head}. Request diff evidence.")
             for tag,num in sorted(counts.items())]
    tasks.append(dict(id="trace", need="pull-request", after=[t["id"] for t in tasks],
                      brief="Check evidence against the approved base and head. Identify remaining human decisions."))
    return {"ticket":ticket,"crew":crew,"tasks":tasks}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ticket", required=True)
    p.add_argument("--crew", required=True, choices=CREWS)
    p.add_argument("--base", required=True)
    p.add_argument("--head", required=True)
    a = p.parse_args()
    proposal = draft(sys.stdin.buffer.read(1048577), a.ticket, a.crew, a.base, a.head)
    result = plan(proposal,"auto")
    print(json.dumps(dict(suggestion=proposal, plan=result), indent=2))
    sys.exit(2 if result["missing_roles"] else 0)
