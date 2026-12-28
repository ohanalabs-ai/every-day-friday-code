"""Emit Kubernetes lists for the public kagent development installer."""
import json
import sys

crews = {"demo-website": "VOTE-18", "demo-presentation": "SHOP-42"}
roles = {
    "distinguished-engineer": "Report the evidence and gaps. Escalate decisions to the operator.",
    "principal-engineer": "Return scoped assignments and human review requirements.",
    "github-engineer": "Check the supplied pull request evidence only.",
    "kubernetes-engineer": "Distinguish a readiness signal from workload identity.",
    "docker-engineer": "Check the supplied image identity and build evidence.",
}


def roster():
    for crew, ticket in crews.items():
        for role, brief in roles.items():
            name = f"{crew}-{role}"
            for kind, spec in [
                ("Harness", {"kagent": {}, "substrate": {
                    "workerPoolRef": {"name": "kagent-default"},
                    "snapshotPolicy": {"location": f"s3://ate-snapshots/planeo-lab/{name}"}}}),
                ("AgentTemplate", {"description": f"{ticket} {role}",
                                   "systemPrompt": f"{ticket}. {brief} No changes or external calls.",
                                   "modelConfig": {"name": "default-model-config"}}),
                ("Agent", {"harnessRef": {"name": name}, "template": {"ref": {"name": name}}}),
            ]:
                yield {"apiVersion": "api.kagent.dev/v1alpha3", "kind": kind,
                       "metadata": {"name": name, "namespace": "kagent",
                                    "labels": {"lab": "planeo", "crew": crew}}, "spec": spec}


def model():
    ns = "lab-model"
    yield {"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": ns}}
    identity = {"namespace": ns, "name": "mockllm"}
    labels = {"app": "mockllm"}
    rules = []
    for ticket in crews.values():
        for role in roles:
            marker = f"{ticket}/{role}"
            rules.append({
                "name": marker.replace("/", "-"),
                "match": {"match_type": "contains", "message": {"role": "user", "content": marker}},
                "response": {"id": "chatcmpl-demo", "object": "chat.completion", "created": 1760313600,
                             "model": "gpt-4.1-mini", "choices": [{"index": 0, "finish_reason": "stop",
                             "message": {"role": "assistant", "content": f"FIXTURE ACK {marker}"}}],
                             "usage": {"prompt_tokens": 5, "completion_tokens": 4, "total_tokens": 9}}})
    yield {"apiVersion": "v1", "kind": "ConfigMap", "metadata": identity,
           "data": {"config.json": json.dumps({"listen_addr": "0.0.0.0:8090", "openai": rules})}}
    container = {"name": "mockllm", "image": "planeo.local/mockllm:v0.1.0", "imagePullPolicy": "Never",
                 "securityContext": {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True,
                                     "capabilities": {"drop": ["ALL"]}},
                 "readinessProbe": {"tcpSocket": {"port": 8090}},
                 "volumeMounts": [{"name": "config", "mountPath": "/fixture", "readOnly": True}]}
    pod = {"automountServiceAccountToken": False, "containers": [container],
           "securityContext": {"runAsNonRoot": True, "seccompProfile": {"type": "RuntimeDefault"}},
           "volumes": [{"name": "config", "configMap": {"name": "mockllm"}}]}
    yield {"apiVersion": "apps/v1", "kind": "Deployment", "metadata": identity, "spec": {
        "selector": {"matchLabels": labels}, "template": {"metadata": {"labels": labels}, "spec": pod}}}
    yield {"apiVersion": "v1", "kind": "Service", "metadata": identity,
           "spec": {"selector": labels, "ports": [{"name": "http", "port": 8090}]}}


if __name__ == "__main__":
    objects = {"model": model, "agents": roster}[sys.argv[1]]()
    print(json.dumps({"apiVersion": "v1", "kind": "List", "items": list(objects)}, indent=2))
