"""Only the built-in clean fixture goes to native third-party parsers."""

import ast
from collections import defaultdict, deque
import json
from pathlib import Path
import subprocess
import sys

from prepare import check, release


def import_edges(source, revision):
    """Approximate local dependencies for Python packages rooted at the project directory."""
    paths = {p.relative_to(source).as_posix(): p for p in source.rglob("*.py")}
    modules = {p[:-3].replace("/", ".").removesuffix(".__init__"): p for p in paths}
    edges, failed = set(), []
    for path, file in paths.items():
        package = path.split("/")[:-1]
        try:
            tree = ast.parse(file.read_bytes(), filename=path)
        except (SyntaxError, ValueError, RecursionError, UnicodeError):
            failed.append({"file": path, "revision": revision})
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                prefix = package[:len(package) - node.level + 1] if node.level else []
                name = ".".join(prefix + ([node.module] if node.module else []))
                names = [name] + [f"{name}.{a.name}" for a in node.names]
            else:
                continue
            edges.update((path, modules[n]) for n in names if n in modules and modules[n] != path)
    return edges, failed


def impact(changed, sources):
    edges = set()
    failed = []
    for revision, path in sources:
        found, errors = import_edges(path, revision)
        edges |= found
        failed.extend(errors)
    incoming = defaultdict(set)
    for caller, dependency in edges:
        incoming[dependency].add(caller)
    distance = {p: 0 for p in changed}
    pending = deque(changed)
    while pending:
        node = pending.popleft()
        for caller in sorted(incoming[node]):
            if caller not in distance:
                distance[caller] = distance[node] + 1
                pending.append(caller)
    return {
        "scope": "Changed paths plus static Python imports at repository root, union of revisions",
        "changed": changed,
        "caller_to_dependency": sorted(edges),
        "affected": [{"path": p, "hops": d} for p, d in distance.items() if d],
        "parse_failures": failed,
        "manual_review": "Non-Python and dynamic dependencies, generated code and runtime calls",
    }


def compare_fixture(source, tools, env):
    ripwire = tools / "ripwire"
    check(ripwire.read_bytes(), release()[2])
    result = subprocess.run([ripwire, ".", "--impact=sign_invoice", "--json"],
                            text=True, cwd=source, env=env, timeout=45,
                            capture_output=True, check=True)
    rip = json.loads(result.stdout)
    graphify = Path(sys.executable).parent / "graphify"
    subprocess.run([graphify, "extract", ".", "--code-only"], cwd=source,
                   env=dict(env, GRAPHIFY_BACKEND="none"), timeout=90, capture_output=True, check=True)
    graph = json.loads((source / "graphify-out/graph.json").read_text())
    version = graph["graph"]["graphify_version"]
    if version != "0.9.136":
        raise ValueError("Use graphifyy==0.9.136 for this comparison")
    files = {n["id"]: n["source_file"] for n in graph["nodes"]}
    calls = sorted((files[e["source"]], files[e["target"]]) for e in graph["links"]
                   if e["relation"] == "calls")
    expected = {"checkout.py", "routes.py", "test_order.py"}
    reaches = {x["p"].split(":")[0] for x in rip["impact"]}
    chain = {("checkout.py", "signer.py"), ("routes.py", "checkout.py"), ("test_order.py", "routes.py")}
    if not chain.issubset(calls) or reaches != expected or rip["defs"] != 1 or rip["capped"]:
        raise ValueError("The two tools did not recover the expected fixture chain")
    return {
        "symbol": "sign_invoice",
        "ripwire": {"release": "0.7.3", "impact": rip["impact"], "counts_floor": rip["counts_floor"]},
        "graphify": {"version": version, "nodes": len(files), "links": len(graph["links"]),
                     "calls": calls},
    }
