"""Evaluate review paths against fixed, synthetic PRs. The LLM sees no expected labels."""
import argparse
import concurrent.futures
import http.client
import json
from pathlib import Path
import random
import re
import statistics
import time

HERE = Path(__file__).resolve().parent
# Each change has one independently known invariant.
CHANGES = {
    "K": ("k8s", "Deployment must have at least 2 replicas.", "replicas: 0", "replicas: 3"),
    "D": ("docker", "Container FROM must use a sha256 digest.", "FROM api:latest", "FROM api@sha256:" + "a" * 64),
    "G": ("github", "CODEOWNERS must include @payments.", "/pay @sales", "/pay @payments"),
}
CASES = ["K", "g", "Dg", "dG", "KdG", "kDg"]
METHODS = ["single", "fixed", "selected", "selected_skill"]
# Uppercase in the private case key denotes a violated requirement.
SKILL = (HERE / "vendor/restricted-tool-subagent.md").read_text().split("## Why")[0]
PATTERN = (HERE / "vendor/multi-agent-patterns.md").read_text().split("| Dependency")[0]


def request(port, prompt, budget):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
    try:
        body = json.dumps(dict(model="model.gguf", messages=[dict(role="user", content=prompt)],
                               max_tokens=budget, temperature=0, seed=17, cache_prompt=False))
        conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status} from local model")
        data = json.loads(response.read())
    finally:
        conn.close()
    message = data["choices"][0]["message"]["content"]
    usage = data["usage"]
    return message, usage["prompt_tokens"], usage["completion_tokens"]


def evaluate(port, case, method):
    start = time.perf_counter()
    changes = {k.upper(): CHANGES[k.upper()][1] + "\n+ " + CHANGES[k.upper()][2 if k.isupper() else 3]
               for k in case}
    expected = sorted(k for k in case if k.isupper())
    if method == "single":
        groups = [list(changes)]
    elif method == "fixed":
        groups = [[k] for k in CHANGES]
    else:
        groups = [[k] for k in changes]
    def worker(keys):
        evidence = "\n".join(k + " " + changes.get(k, "No relevant change. Pass.") for k in keys)
        prefix = PATTERN + "\n" + SKILL + "\n" if method == "selected_skill" else ""
        prompt = (prefix + "Review this pull request. Compare each new line to its rule. "
                  "Return only the uppercase letter IDs of violations separated by spaces, "
                  "or NONE if all pass. Use only IDs from the changes below.\n" + evidence + "\nAnswer:")
        result, p, c = request(port, prompt, 24 // len(groups))
        normalized = result.strip().strip("*.` ")
        valid = bool(re.fullmatch(r"NONE|[KDG](?: [KDG])*", normalized))
        picks = normalized.split() if valid and normalized != "NONE" else []
        return dict(keys=keys, answer=result, ids=picks, valid=valid and set(picks) <= set(keys), input=p, output=c)
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(groups)) as pool:
        calls = list(pool.map(worker, groups))
    actual = sorted(k for call in calls for k in call["ids"])
    valid = all(c["valid"] for c in calls)
    return dict(case=case, method=method, expected=expected, actual=actual, valid=valid,
                correct=valid and actual == expected, seconds=round(time.perf_counter()-start, 3),
                input=sum(c["input"] for c in calls), output=sum(c["output"] for c in calls), calls=calls)


def summarize(rows):
    for method in METHODS:
        group = [r for r in rows if r["method"] == method]
        print(method, "n", len(group), "correct", sum(r["correct"] for r in group),
              "invalid", sum(not r["valid"] for r in group),
              "median seconds", round(statistics.median(r["seconds"] for r in group), 3),
              "tokens", sum(r["input"] + r["output"] for r in group))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=18981)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--rounds", type=int, default=1)
    a = parser.parse_args()
    if not 1 <= a.rounds <= 20:
        parser.error("Choose 1 to 20 rounds")
    rows = []
    rng = random.Random(17)
    with a.out.open("x") as dest:
        request(a.port, "Return only OK", 4)
        for i in range(a.rounds):
            for case in CASES:
                for method in rng.sample(METHODS, len(METHODS)):
                    row = evaluate(a.port, case, method)
                    rows.append(row)
                    print(json.dumps(row), file=dest, flush=True)
    summarize(rows)
