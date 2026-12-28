import argparse
import json
import os
from pathlib import Path
import sys

from execute import execute
from staff import CREWS, METHODS, infer, plan


def main():
    os.umask(0o077)
    p = argparse.ArgumentParser(description="Plan first. Executions require a fresh output directory.")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--job", type=Path)
    source.add_argument("--request")
    p.add_argument("--crew", choices=CREWS, default="demo-website")
    p.add_argument("--ticket", default="VOTE-18")
    p.add_argument("--method", choices=METHODS, default="auto")
    p.add_argument("--history", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--transport", choices=["fixture","local","stub","gateway","kind"], default="fixture")
    p.add_argument("--port", type=int, default=18981)
    p.add_argument("--friday", type=Path)
    p.add_argument("--routes", type=Path)
    p.add_argument("--confirm", action="store_true")
    p.add_argument("--sign", choices=["off","combined","custody","openexecution"], default="off")
    p.add_argument("--trust", type=Path)
    a = p.parse_args()
    history = json.loads(a.history.read_text()) if a.history else None
    job = json.loads(a.job.read_text()) if a.job else infer(a.request, a.crew, a.ticket)
    decision = plan(job, a.method, history)
    if a.request:
        if a.out:
            p.error("Review inferred tasks and save a --job before executing")
        print(json.dumps({"suggestion":job, "plan":decision}, indent=2))
    elif not a.out or decision["missing_roles"]:
        print(json.dumps(decision, indent=2))
    else:
        print(json.dumps(execute(job, decision, a), indent=2))
    return 2 if decision["missing_roles"] else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, TypeError, OSError, KeyError) as exc:
        sys.exit(str(exc))
