"""A/B test a full existing coordination skill on staffing, without calling any tools."""
import argparse
import json
import random
from benchmark import request, HERE

CASES = [
    ("Only CODEOWNERS changes", ["github"]),
    ("Review the new Dockerfile base image", ["docker"]),
    ("Review the Kubernetes Deployment readinessProbe", ["k8s"]),
    ("Check both Deployment readiness and Dockerfile image identity", ["docker", "k8s"]),
    ("Review a payroll tax rule. No listed specialist has this expertise", ["missing"]),
    ("Check CODEOWNERS and a change to Dockerfile", ["github", "docker"]),
]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--port", type=int, default=18981)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    skills = {"none": "", "multi-agent-patterns": (HERE/"vendor/multi-agent-patterns.md").read_text()}
    counts = dict.fromkeys(skills, 0)
    rng = random.Random(43)
    with open(a.out, "x") as out:
        for brief, wanted in CASES:
            for name in rng.sample(list(skills), 2):
                prompt = skills[name] + """
Choose only necessary experts for this request. github owns CODEOWNERS, docker owns container
image review, k8s owns Kubernetes readiness. For unsupported tasks use missing. Output only one
or more of these exact lowercase labels separated by spaces. No other text.
Request: """ + brief
                text, inp, gen = request(a.port, prompt, 24)
                correct = sorted(text.strip().split()) == sorted(wanted)
                counts[name] += int(correct)
                print(json.dumps(dict(case=brief, skill=name, expected=wanted, answer=text,
                                      correct=correct, input=inp, output=gen)), file=out, flush=True)
    print("exact matches out of", len(CASES), counts)


if __name__ == "__main__":
    main()
