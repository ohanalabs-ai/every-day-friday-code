"""Compile operator-reviewed outcomes into routing counts, without editing or promoting the roster."""
import json
import re
import sys

from staff import CREWS, require, roster


def aggregate(records):
    history = {}
    seen = set()
    roles = roster()
    for record in records:
        require(set(record) == {"crew","ticket","owner","need","passed","evidence_sha256","reviewer"},
                "unexpected outcome fields")
        crew, role, need = record["crew"], record["owner"], record["need"]
        require(crew in CREWS and role in roles and need in roles[role]["tags"], "unapproved role or scope")
        require(type(record["passed"]) is bool and re.fullmatch("[0-9a-f]{64}",record["evidence_sha256"])
                and re.fullmatch("[A-Z]{2,10}-[0-9]{1,8}",record["ticket"])
                and re.fullmatch("[a-z0-9-]{1,48}", record["reviewer"]), "invalid outcome")
        key = (crew,record["ticket"],role,need)
        require(key not in seen, "duplicate outcome, resolve before importing")
        seen.add(key)
        pair = history.setdefault(crew,{}).setdefault(role,{}).setdefault(need,[0,0])
        pair[0] += int(record["passed"])
        pair[1] += 1
    return history


if __name__ == "__main__":
    print(json.dumps(aggregate(json.loads(line) for line in sys.stdin), indent=2))
