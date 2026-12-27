import test from "node:test";
import assert from "node:assert/strict";
import { humanTargets } from "../src/client/human-target.js";
import { TERMINAL_VIEW } from "../src/terminal-view.js";
import { hasScreen, screenArgs } from "../src/runner/screen-args.js";
import type { SessionState } from "../src/session/projection.js";
import type { TurnSpec } from "../src/runner/adapters.js";

const sample = (extra = {}) =>
  ({
    id: "vote",
    ownerId: "local",
    options: {},
    lanes: [{ id: "x", name: "VotePrincipal" }],
    engines: {
      x: { hostId: "local", online: true, cwd: "/repo A", tool: "claude", ...extra },
      y: { hostId: "local", online: true, cwd: "/repo B", tool: "codex" },
    },
  }) as unknown as SessionState;
const targets = (s: SessionState) => humanTargets(s, "local", [], "x", false);

test("thread TUI retains Claude hooks and settings, with no unsupported Codex TUI", () => {
  assert.equal(TERMINAL_VIEW, true);
  assert.ok(hasScreen("claude"));
  assert.ok(!hasScreen("codex"));
  const args = screenArgs({ mode: "plan", ownSettings: { file: "/trusted/settings.json", plugin: "/guard" } } as TurnSpec, {
    settingsFile: "/trusted/settings.json",
    fresh: "fixture",
  });
  assert.equal(args.filter((x) => x === "--settings").length, 1);
  assert.equal(args[args.indexOf("--settings") + 1], "/trusted/settings.json");
  assert.equal(args[args.indexOf("--plugin-dir") + 1], "/guard");
  assert.equal(args[args.indexOf("--permission-mode") + 1], "plan");
});
test("manual shell identity includes the lane, folder, account and room", () => {
  const all = humanTargets(sample(), "local", [], "", false);
  assert.deepEqual(
    all.map((t) => t.cwd),
    ["/repo A", "/repo B"],
  );
  assert.notEqual(all[0]!.key, all[1]!.key);
  assert.notEqual(all[0]!.key, targets(sample({ cwd: "/repo B" }))[0]!.key);
  assert.notEqual(all[0]!.key, targets(sample({ account: { id: "work" } }))[0]!.key);
  assert.notEqual(all[0]!.key, targets({ ...sample(), id: "shop" })[0]!.key);
});
test("reject wrong user, host, missing path, stale and sandbox targets", () => {
  assert.deepEqual(humanTargets(sample(), "visitor", [], "x", false), []);
  assert.deepEqual(humanTargets(sample(), "local", [], "x", true), []);
  for (const swap of [
    { hostId: "other" },
    { online: false },
    { sandbox: {} },
    { computer: "remote" },
    { cwd: "" },
    { cwd: "relative" },
    { cwd: "/tmp/x\nb" },
  ])
    assert.deepEqual(targets(sample(swap)), []);
});
test("a local seat with no engine shows only its named agent folder", () => {
  const state = { ...sample(), options: { team: true }, engines: {} } as SessionState;
  const seat = { lane: "x", m: { folder: "/demo/VotePrincipal", name: "VotePrincipal", tool: "claude", projects: ["/not-confirmed"] } };
  assert.equal(humanTargets(state, "local", [seat], "", false)[0]?.cwd, seat.m.folder);
  assert.deepEqual(humanTargets(state, "local", [{ ...seat, m: { ...seat.m, machine: "other" } }], "", false), []);
});
