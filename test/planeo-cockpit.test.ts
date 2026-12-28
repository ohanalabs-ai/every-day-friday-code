import { test } from "node:test";
import assert from "node:assert/strict";
import { advance, plan, gate, edges, type Run, type Crew } from "../src/cockpit/crew.js";
import { installReader, graphFor } from "../src/cockpit/graph.js";
import { parseTrivy } from "../src/cockpit/trivy.js";
import { claudeCloud } from "../src/client/cockpit/RouteMark.js";

test("the same capabilities get separate handoffs in Friday's planner", () => {
  for (const id of ["vote", "shop"] as const) {
    const tasks = plan(id);
    assert.equal(tasks.length, 7);
    assert.ok(tasks.every((t) => t.next.startsWith(id === "vote" ? "Vote" : "Shop")));
    assert.deepEqual(
      tasks.map((t) => t.after),
      [[], ["s1"], ["s2"], ["s2"], ["s3", "s4"], ["s5"], ["s6"]],
    );
    assert.ok(tasks.every((t) => t.owns.length === 0));
  }
});
test("the local review waits, rejects roster agents and ends without merge rights", () => {
  let run: Run = { stage: 0 };
  const assign = { type: "assign", name: "demo-reviewer" } as const;
  assert.equal(advance(run, assign), run);
  for (let i = 0; i < gate; i++) run = advance(run, { type: "next" });
  assert.equal(advance(run, { type: "acknowledged" }), run);
  for (const name of ["PlaneoCTO", "voteDE", "ShopPrincipal", "bad@name", "ci-bot", "ci[bot]"])
    assert.equal(advance(run, { ...assign, name }), run);
  const pending = advance(run, assign);
  for (const type of ["acknowledged", "changes"] as const) {
    const done = advance(pending, { type });
    assert.equal(done.review?.decision, type);
    assert.equal(advance(done, assign), done);
    assert.deepEqual(advance(done, { type: "restart" }), { stage: 0 });
  }
});
test("provider badges only for known routes", () => {
  assert.deepEqual(["Bedrock", "AWS", "Vertex", "Foundry", "API key", undefined].map(claudeCloud), [
    "AWS",
    "AWS",
    "Google",
    "Azure",
    undefined,
    undefined,
  ]);
});
test("both scopes reject wrong, missing and unavailable evidence", async () => {
  assert.equal((await graphFor("vote")).source, "fixture");
  await assert.rejects(graphFor("other" as Crew));
  try {
    installReader(async () => edges("vote"));
    assert.equal((await graphFor("vote")).source, "neo4j");
    await assert.rejects(graphFor("shop"));
    installReader(async () => []);
    await assert.rejects(graphFor("vote"));
    installReader(async () => {
      throw Error("down");
    });
    await assert.rejects(graphFor("shop"));
  } finally {
    installReader(undefined);
  }
});
test("Trivy importer only projects bounded CVE fields", () => {
  const report = (...values: unknown[]) => ({ Results: [{ Vulnerabilities: values }] });
  const row = { VulnerabilityID: "CVE-2021-44228", Severity: "CRITICAL", PkgName: "pkg", InstalledVersion: "1", Description: "drop" };
  assert.deepEqual(parseTrivy(report(row, null, { VulnerabilityID: "other" })), [
    { id: row.VulnerabilityID, severity: "CRITICAL", pkg: "pkg", version: "1" },
  ]);
  assert.throws(() => parseTrivy(report(...Array(1001).fill(row))));
  assert.throws(() => parseTrivy(null));
  assert.throws(() => parseTrivy({ Results: [{ Vulnerabilities: {} }] }));
});
