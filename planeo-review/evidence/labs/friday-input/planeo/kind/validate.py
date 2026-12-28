"""Offline verification against a local checkout of kagent v1.0.2 CRDs. Requires PyYAML and jsonschema."""
import json, re, sys
from pathlib import Path
import yaml
from jsonschema import Draft4Validator

resources = json.load(sys.stdin)["items"]
assert len(resources)==30
for kind in ("Harness", "AgentTemplate", "Agent"):
    plural = {"Harness": "harnesses", "AgentTemplate": "agenttemplates", "Agent": "agents"}[kind]
    file = Path(sys.argv[1])/("api.kagent.dev_"+plural+".yaml")
    crd = yaml.safe_load(file.read_text())["spec"]
    schema = next(v["schema"]["openAPIV3Schema"] for v in crd["versions"] if v["name"]=="v1alpha3")
    # Translate the Go POSIX character class in the snapshot URI pattern.
    def translate(v):
        if isinstance(v,dict):
            for key,child in v.items():
                if key == "pattern": v[key]=child.replace("[:space:]",r"\s")
                else: translate(child)
        elif isinstance(v,list):
            for child in v: translate(child)
    translate(schema)
    validators=Draft4Validator(schema)
    group=[x for x in resources if x["kind"]==kind]
    assert len(group)==10 and len({x["metadata"]["name"] for x in group})==10
    for resource in group:
        validators.validate(resource)
        assert resource["metadata"]["namespace"]=="kagent"
        assert re.fullmatch(r"[a-z][a-z0-9-]{1,62}",resource["metadata"]["name"])
        assert resource["apiVersion"]==crd["group"]+"/v1alpha3"
    print("PASS",len(group),kind,"resources (OpenAPI structural checks only)")
