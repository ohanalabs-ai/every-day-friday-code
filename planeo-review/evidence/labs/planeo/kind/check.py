"""Validate a public installer export, or verify a real loopback A2A round trip."""
from contextlib import contextmanager
import http.client
import json
import os
from pathlib import Path
import re
import select
import signal
import subprocess
import sys
import time
import uuid

from roster import crews, roles, roster


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def render(state, run):
    import yaml
    from jsonschema import Draft4Validator
    releases = {
        "kagent-crds": "kagent", "substrate-crds": "ate-system",
        "substrate-podcert": "podcertificate-controller-system",
        "substrate-atelet": "ate-system", "substrate": "ate-system", "kagent": "kagent",
    }
    schemas = {}
    for release, ns in releases.items():
        family = release.split("-")[0]
        version = "1.0.2" if family == "kagent" else "1.1.0-rc.5"
        chart = f"oci://ghcr.io/kagent-dev/{family}/helm/{release}"
        cmd = ["helm", "template", release, chart, "--version", version, "--kube-version", "1.37.0",
               "--namespace", ns, "-f", run / "export/values" / (release + ".yaml")]
        text = subprocess.check_output(cmd, text=True)
        (run / (release + ".yaml")).write_text(text)
        docs = [d for d in yaml.safe_load_all(text) if d]
        require(docs, release)
        print(release, len(docs), "objects")
        if release == "kagent-crds":
            for d in docs:
                for v in d["spec"]["versions"]:
                    if v["name"] == "v1alpha3":
                        schemas[d["spec"]["names"]["kind"]] = v["schema"]["openAPIV3Schema"]
        if release == "kagent":
            model = next(d for d in docs if d["kind"] == "ModelConfig")
            require(model["metadata"]["name"] == "default-model-config", "unexpected model")
            endpoint = model["spec"].get("openAI", {})
            require(model["spec"]["provider"] == "OpenAI" and
                    endpoint.get("baseUrl") == "http://mockllm.lab-model.svc.cluster.local:8090/v1" and
                    endpoint.get("apiFormat") == "chatCompletions", "mock model not selected")
            pool = next(d for d in docs if d["kind"] == "WorkerPool")
            require(pool["metadata"]["name"] == "kagent-default" and
                    pool["spec"]["workerImage"] == "ghcr.io/kagent-dev/substrate/ateworker-gvisor:v1.1.0-rc.5" and
                    [c["name"] for c in pool["spec"]["sandboxClasses"]] == ["gvisor"], "pool mismatch")
    objects = json.loads((state / "agents.json").read_text())["items"]
    require(len(objects) == 30 and objects == list(roster()), "unexpected roster")
    for obj in objects:
        # Translate the one POSIX whitespace class in the Go schema to Python regex syntax.
        schema = json.loads(json.dumps(schemas[obj["kind"]]).replace("[:space:]", r"\\s"))
        Draft4Validator(schema).validate(obj)
    print("PASS 30 resources against the rendered v1alpha3 schemas. No cluster contacted.")


def ready():
    expected = {o["metadata"]["name"] for o in roster() if o["kind"] == "Agent"}
    agents = json.load(sys.stdin)["items"]
    require(len(agents) == len(expected) and {o["metadata"]["name"] for o in agents} == expected,
            "Unexpected or missing agents")
    for agent in agents:
        meta = agent["metadata"]
        generation = meta.get("generation")
        require(meta.get("namespace") == "kagent" and not meta.get("deletionTimestamp") and
                type(generation) is int and generation > 0 and
                any(c.get("type") == "Ready" and c.get("status") == "True" and
                    c.get("observedGeneration") == generation
                    for c in agent.get("status", {}).get("conditions", [])),
                meta["name"] + " is not ready for its current generation")
    print("Ready", len(expected))


@contextmanager
def forward():
    # kubectl selects the port atomically. Never reuse a pre-existing listener.
    cmd = ["kubectl", "--kubeconfig", os.environ["KUBECONFIG"], "--context", "kind-planeo-lab",
           "-n", "kagent", "port-forward", "--address", "127.0.0.1", "service/kagent-controller", ":8083"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            require(select.select([proc.stdout], [], [], 45)[0], "port-forward startup timed out")
            line = proc.stdout.readline().strip()
            bound = re.fullmatch(rb"Forwarding from 127\.0\.0\.1:([0-9]+) -> 8083", line)
            require(bound and proc.poll() is None, "kubectl failed to bind the lab port")
            yield proc, int(bound[1])
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def rejected(error):
    """The only retryable rejection in kagent's HTTP e2e client (A2A Go v2.7)."""
    if not isinstance(error, dict) or error.get("code") != -32004:
        return False
    details = error.get("data")
    return isinstance(details, list) and any(
        isinstance(d, dict) and d.get("@type") == "type.googleapis.com/google.rpc.ErrorInfo" and
        d.get("domain") == "a2a-protocol.org" and isinstance(d.get("metadata"), dict) and
        d["metadata"].get("reason") == "KAGENT_SEND_NOT_ACCEPTED" for d in details)


def request(tunnel, route, payload):
    proc, port = tunnel
    deadline = time.monotonic() + 30
    while True:
        require(proc.poll() is None, "lab port-forward exited")
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=180)
        try:
            conn.request("POST", route, json.dumps(payload),
                         {"Content-Type": "application/json", "Accept": "application/json", "A2A-Version": "1.0"})
            response = conn.getresponse()
            require(response.status == 200, f"A2A HTTP {response.status}")
            raw = response.read(1024 * 1024 + 1)
            require(len(raw) <= 1024 * 1024, "oversized A2A response")
            data = json.loads(raw)
        except (ValueError, OSError, http.client.HTTPException) as exc:
            raise SystemExit("A2A transport or decoding failed: " + type(exc).__name__) from None
        finally:
            conn.close()
        require(proc.poll() is None, "lab port-forward exited")
        require(isinstance(data, dict) and data.get("jsonrpc") == "2.0" and
                data.get("id") == payload["id"], "invalid A2A response envelope")
        if "error" not in data:
            require(isinstance(data.get("result"), dict), "missing A2A result")
            return data["result"]
        require("result" not in data and rejected(data["error"]), "A2A request failed")
        require(time.monotonic() < deadline, "kagent did not accept the request within 30s")
        time.sleep(0.5)


def invoke(tunnel, crew, role, marker, context=None):
    """Only the isolated public lab. No bearer, production URLs or arbitrary input."""
    require(crew in crews and role in roles, "unknown role")
    mid = str(uuid.uuid4())
    msg = {"role": "ROLE_USER", "messageId": mid, "parts": [{"text": marker}]}
    if context:
        msg["contextId"] = context
    payload = {"jsonrpc": "2.0", "method": "SendMessage", "id": mid, "params": {"message": msg}}
    result = request(tunnel, f"/agents/kagent/{crew}-{role}/", payload)
    task = result.get("task", result)
    require(isinstance(task, dict) and isinstance(task.get("status"), dict), "missing A2A task status")
    status = task["status"]
    require(status.get("state") in ("TASK_STATE_COMPLETED", "COMPLETED"), "task incomplete")
    artifacts = task.get("artifacts", [])
    require(isinstance(artifacts, list), "invalid A2A artifacts")
    require(any(isinstance(p, dict) and p.get("text") == "FIXTURE ACK " + marker
                for item in artifacts + [status.get("message")] if isinstance(item, dict)
                and isinstance(item.get("parts"), list) for p in item["parts"]), "no fixture acknowledgement")
    require(all(isinstance(task.get(k), str) and task[k].strip() and task[k].isprintable()
                for k in ("contextId", "id")), "invalid task or context ID")
    return task["contextId"], task["id"]


def smoke():
    with forward() as tunnel:
        for crew, ticket in crews.items():
            for role in roles:
                marker = ticket + "/" + role
                context, first = invoke(tunnel, crew, role, marker)
                again, second = invoke(tunnel, crew, role, marker, context)
                require(context == again and first != second, "unexpected context or task reuse")
                print(crew, role, "PASS", context, first, second)


if __name__ == "__main__":
    if sys.argv[1] == "render":
        render(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "ready":
        ready()
    elif sys.argv[1] == "call":
        crew, role = sys.argv[2:]
        require(crew in crews and role in roles, "unknown lab target")
        marker = crews[crew] + "/" + role
        with forward() as tunnel:
            context, task = invoke(tunnel, crew, role, marker)
            print(json.dumps(dict(text="FIXTURE ACK " + marker, contextId=context, taskId=task, marker_only=True)))
    elif sys.argv[1] == "smoke":
        signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))
        smoke()
    else:
        raise SystemExit("Expected ready, smoke or render")
