"""Resolve an operator-reviewed task graph against a local OKF roster."""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent
METHODS = ("auto", "single", "fixed", "parallel", "sequence", "handoff", "supervisor",
           "network", "debate", "critique", "approval", "router")
CREWS = {"demo-website": "Vote", "demo-presentation": "Shop"}
ALLOWED = ("github", "docker", "k8s")
SLUG = re.compile(r"[a-z][a-z0-9-]{0,48}")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def roster(directory=ROOT/"roster"):
    # A deliberately narrow OKF Markdown subset. No YAML constructors or file execution.
    catalog = {}
    index = (directory/"index.md").read_text()
    log = (directory/"log.md").read_text()
    require("type: index" in index and "type: log" in log, "missing roster history")
    for path in sorted((directory/"roles").glob("*.md")):
        require(not path.is_symlink() and f"roles/{path.name}" in index, "unindexed definition")
        fields = dict(line.split(": ", 1) for line in path.read_text().split("---")[1].strip().splitlines())
        if fields.get("status") != "approved" or fields.get("type") != "agent_role":
            continue
        role = fields["id"]
        require(role in ALLOWED and role == path.stem and role not in catalog, "invalid role")
        fields["tags"] = json.loads(fields["tags"])
        catalog[role] = fields
    return catalog


def validate(job):
    require(set(job) == {"ticket", "crew", "tasks"}, "expected ticket, crew, tasks")
    require(job["crew"] in CREWS and re.fullmatch(r"[A-Z]{2,10}-[0-9]{1,8}", job["ticket"]), "scope")
    tasks = job["tasks"]
    require(isinstance(tasks, list) and 1 <= len(tasks) <= 12, "task budget")
    ids = set()
    for task in tasks:
        require(set(task) == {"id", "need", "after", "brief"}, "one need per task")
        key = task["id"]
        require(SLUG.fullmatch(key) and key not in ids and SLUG.fullmatch(task["need"]), "invalid task")
        require(isinstance(task["brief"], str) and 0 < len(task["brief"]) <= 600, "brief required")
        require(isinstance(task["after"], list) and len(task["after"]) <= 12, "invalid dependencies")
        require(all(isinstance(dep, str) and SLUG.fullmatch(dep) for dep in task["after"])
                and len(set(task["after"])) == len(task["after"]), "invalid dependency")
        ids.add(key)
    levels, done = [], set()
    while len(done) < len(tasks):
        batch = [t["id"] for t in tasks if t["id"] not in done and set(t["after"]) <= done]
        require(batch, "cycle or missing dependency")
        levels.append(batch)
        done.update(batch)
    return levels


def plan(job, method, history=None):
    require(method in METHODS, "unknown process")
    levels = validate(job)
    available = roster()
    # Only operator-approved, scoped historical counts are accepted from the host.
    history = history or {}
    assigned, gaps, selected = {}, [], []
    for t in job["tasks"]:
        candidates = []
        for role, meta in available.items():
            if t["need"] not in meta["tags"]:
                continue
            record = history.get(job["crew"], {}).get(role, {}).get(t["need"], [0, 0])
            passed, total = record
            require(type(passed) is int and type(total) is int and 0 <= passed <= total, "invalid history")
            score = (passed + 2) / (total + 3)
            candidates.append((score, role))
        candidates.sort(reverse=True)
        if (not candidates or candidates[0][0] < .60 or
                (len(candidates) > 1 and candidates[0][0] == candidates[1][0])):
            reason = "missing" if not candidates else "low-confidence-or-tie"
            gaps.append(dict(task=t["id"], need=t["need"], reason=reason,
                             draft={"type":"agent_role", "tags":[t["need"]], "status":"draft", "tools":[]}))
            continue
        score, role = candidates[0]
        assigned[t["id"]] = dict(owner=role, confidence=round(score, 3),
                                  tool=available[role]["tool"], provider=available[role]["provider"])
        if role not in selected:
            selected.append(role)
    requested = method
    if method == "auto":
        method = "single" if len(selected) <= 1 else (
            "supervisor" if len(levels) > 1 else "parallel")
    if method == "fixed":
        selected = list(available)
    if method == "single":
        selected = ["principal"]
        for item in assigned.values():
            item.update(owner="principal", provider="claude", tool="supplied-evidence")
    if method in ("sequence", "handoff", "router", "single"):
        levels = [[key] for level in levels for key in level]
    return dict(crew=job["crew"], ticket=job["ticket"], requested=requested, method=method,
                seats=selected, assignments=assigned, levels=levels, missing_roles=gaps,
                state="blocked" if gaps else "planned", reviewer="human", merge_authority=False)


def infer(text, crew, ticket):
    # Suggest a draft from descriptions. Operators review scope and dependencies before dispatch.
    signals = {"ownership": r"codeowners|ownership", "workflow": r"\.github/workflows|actions workflow",
               "readiness": r"readiness|replica|deployment|kubernetes|k8s", "service": r"service\.yaml",
               "image": r"dockerfile|container image|docker", "sbom": r"\bsbom\b",
               "provenance": r"build provenance", "pull-request": r"pull request|review pr",
               "post-quantum": r"post.quantum|ml.dsa|ml.kem", "compliance": r"cmmc|fips",
               "identity": r"oauth|oidc|saml"}
    needs = [k for k, pattern in signals.items() if re.search(pattern, text, re.I)] or ["unclassified"]
    return dict(crew=crew, ticket=ticket, tasks=[
        dict(id=f"check-{need}", need=need, brief=f"Assess {need} from this request: {text[:470]}", after=[])
        for need in needs])
