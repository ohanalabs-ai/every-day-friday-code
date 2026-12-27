// Attach to the existing disposable rehearsal. No template owns credentials.
import { readFileSync } from "node:fs";
import { loadRoster } from "../roster.mjs";
const image = process.argv[2];
if (!/^[a-zA-Z0-9./_:-]+@sha256:[a-f0-9]{64}$/.test(image || "")) throw Error("Expected the approved digest-pinned harness image.");
const bundle = JSON.parse(readFileSync(new URL("../friday-crew.json", import.meta.url), "utf8"));
const items = [];
for (const binding of loadRoster()) {
  const name = binding.crew + "-" + binding.agent;
  const role = bundle.teammates.find((t) => t.name === binding.name).role;
  const add = (kind, spec) =>
    items.push({
      apiVersion: "api.kagent.dev/v1alpha3",
      kind,
      metadata: { namespace: "kagent", name, labels: { "app.kubernetes.io/part-of": "planeo-friday", "planeo.dev/crew": binding.crew } },
      spec,
    });
  add("Harness", {
    kagent: {},
    workload: { image },
    substrate: { workerPoolRef: { name: "kagent-default" }, snapshotPolicy: { location: "s3://ate-snapshots/planeo-friday/" + name } },
  });
  add("AgentTemplate", {
    description: binding.ticket + " · " + binding.name,
    modelConfig: { name: "default-model-config" },
    systemPrompt: role,
  });
  add("Agent", { template: { ref: { name } }, harnessRef: { name } });
}
console.log(JSON.stringify({ apiVersion: "v1", kind: "List", items }, null, 2));
