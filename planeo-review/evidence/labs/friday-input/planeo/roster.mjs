import { readFileSync } from "node:fs";
import assert from "node:assert/strict";
const data = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url), "utf8"));
export const crews = ["demo-website", "demo-presentation"];
export function loadRoster() {
  const layout = data("layout.json");
  const rows = [];
  for (const crew of crews) {
    const [local, remote] = ["local", "remote"].map((mode) => data("demos/" + crew + "/" + mode + ".json"));
    assert.equal(local.crew, crew);
    assert.equal(remote.crew, crew);
    assert.equal(local.execution, "local");
    assert.equal(remote.execution, "remote");
    assert.equal(remote.protocol, "a2a-1.0");
    assert.equal(local.ticket, remote.ticket);
    assert.ok(layout.rooms.some((r) => r.team === crew && r.name.startsWith(local.ticket + " · ")));
    const names = layout.assignments
      .filter((a) => a.team === crew)
      .map((a) => a.name)
      .sort();
    assert.deepEqual(Object.keys(local.agents).sort(), names);
    assert.deepEqual(Object.keys(remote.agents).sort(), names);
    assert.equal(new Set(Object.values(remote.agents)).size, names.length);
    for (const name of names) {
      const tool = local.agents[name],
        agent = remote.agents[name];
      assert.ok(["claude", "codex"].includes(tool));
      for (const value of [agent, remote.namespace]) assert.match(value, /^[a-z][a-z0-9-]{0,61}[a-z0-9]$/);
      rows.push({ crew, name, agent, tool, ticket: local.ticket, namespace: remote.namespace });
    }
  }
  return rows;
}
