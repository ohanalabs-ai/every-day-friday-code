// Fresh isolated data only. Use the fork's current runner and native layout API.
import { readFileSync, mkdtempSync, mkdirSync, writeFileSync, unlinkSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";
import { tmpdir } from "node:os";
import { randomBytes } from "node:crypto";
import assert from "node:assert/strict";
import { promisify } from "node:util";
import { execFile } from "node:child_process";
const sha = "planeo-pilot-v1";
const data = (name) => JSON.parse(readFileSync(new URL("../" + name, import.meta.url), "utf8"));
const bundle = data("friday-crew.json"),
  layout = data("layout.json");
const { loadRoster } = await import("../roster.mjs");
for (const binding of loadRoster()) {
  const mate = bundle.teammates.find((m) => m.name === binding.name);
  if (mate) mate.tool = binding.tool;
}
const prepare = process.env.PLANEO_PREPARE;
const root = prepare ? resolve(prepare) : mkdtempSync(join(tmpdir(), "planeo-friday-"));
if (prepare) mkdirSync(root, { mode: 0o700 }); // fail on an existing path
const home = join(root, "friday-data");
mkdirSync(home, { mode: 0o700 });
Object.assign(process.env, {
  HOME: root,
  USERPROFILE: root,
  FRIDAY_HOME: home,
  FRIDAY_STATE_DIR: join(root, "runner"),
  FRIDAY_EDITION: "local",
  FRIDAY_NO_TELEMETRY: "1",
  FRIDAY_TEAMMATES_DRY: "1",
});
const src = (mod) => import(pathToFileURL(resolve("src", mod + ".ts")).href);
const { useFridayHome } = await src("own-home");
useFridayHome(home);
const { createApp } = await src("app");
const { freePort } = await src("local/start");
const { localKV } = await src("local/kv");
const { NO_MODELS } = await src("local/no-models");
const { writeOutsideShim, outsideToken } = await src("local/outside-mcp");
const { localKey, enterLink } = await src("local/local-key");
const { keyServer } = await src("runner/dial");
const { workflowChecks, workflowTasks, stagesOf } = await src("team-workflow-model");
const secret = randomBytes(32).toString("base64url");
console.log("Friday 0.4.25", sha, "• Node", process.version);
console.log(prepare ? "New standalone profile:" : "Fresh temporary profile:", root);
writeFileSync(join(home, "secret"), secret, { mode: 0o600, flag: "wx" });
async function run(seed, view) {
  const kv = await localKV(home, 2000, { version: "0.4.25" });
  const port = await freePort(0),
    url = "http://127.0.0.1:" + port;
  const key = localKey(home);
  const headers = { "content-type": "application/json", "x-friday-key": key, origin: url };
  keyServer(url, key);
  let app;
  try {
    const outside = { token: outsideToken(home), shim: writeOutsideShim(home) };
    app = await createApp({
      port,
      appUrl: url,
      previewOrigin: "http://localhost:" + port,
      redisUrl: "",
      prefix: "friday:",
      secret,
      driverGraceMs: 15000,
      llm: NO_MODELS,
      decisionLog: false,
      dataDir: join(home, "uploads"),
      local: {
        redis: kv.redis,
        sub: kv.sub,
        saves: kv.saves,
        user: { id: "local", name: "Planeo demo" },
        key,
        outside,
        toolUpdates: false,
        models: join(home, "models"),
      },
    });
    await app.restored;
    const api = async (path, method = "GET", body) => {
      const r = await fetch(url + "/api/" + path, { method, headers, body: JSON.stringify(body), redirect: "error" });
      const result = await r.json();
      if (!r.ok) throw Error(method + " " + path + " " + r.status + " " + result.error);
      return result;
    };
    const teamPath = "teammates",
      folders = teamPath + "/folders",
      importPath = teamPath + "/bundle/";
    const preview = async () => (await api(importPath + "preview", "POST", { bundle })).plan;
    if (seed) {
      const old = await api(teamPath);
      assert.equal(
        old.teammates.length + old.rooms.length + (await api(folders)).folders.length + (await api("workflows")).workflows.length,
        0,
      );
      const plan = await preview();
      assert.equal(plan.lines.filter((x) => x.does === "add").length, 20);
      const result = await api(importPath + "add", "POST", { bundle });
      assert.deepEqual(result.failed, []);
      assert.deepEqual(result.added, { teammates: 11, skills: 3, workflows: 6 });
      console.log("PASS import • 11 teammates / 3 skills / 6 workflows");
    }
    let state = await api(teamPath);
    const who = (name) => state.teammates.find((x) => x.name === name).id;
    const room = (name) => state.rooms.find((x) => x.name === name);
    if (seed) {
      for (const { name, members, purpose, project } of layout.rooms) {
        const added = await api(teamPath + "/rooms", "POST", { name, members: members.map(who), purpose, project });
        assert.ok(!added.notJoined?.length);
      }
      state = await api(teamPath);
    }
    const groups = { folders: [], place: {} };
    for (const [i, t] of layout.teams.entries()) {
      const id = "planeo-" + i;
      groups.folders.push({ id, name: t.name, color: t.color, lead: "mate:" + who(t.lead) });
      for (const x of layout.assignments.filter((x) => x.team === t.name)) groups.place["mate:" + who(x.name)] = id;
      for (const x of layout.rooms.filter((x) => x.team === t.name)) groups.place["room:" + room(x.name).id] = id;
    }
    if (seed) {
      await api(folders, "PUT", groups);
      for (const w of (await api("workflows")).workflows) {
        assert.equal(w.room, "team");
        const match = layout.bindings.find((b) => b.workflow === w.name);
        await api("workflows/" + w.id, "PATCH", { ...w, room: room(match.room).id, on: false });
      }
    }
    assert.deepEqual(await api(folders), groups);
    assert.ok(app.teammates.starts.every((x) => x.mode === "plan" && ["claude", "codex"].includes(x.tool)));
    if (seed) assert.equal(app.teammates.starts.length, 26);
    console.log("PASS dry-run hook •", app.teammates.starts.length, "teammate starts simulated");
    assert.equal(state.teammates.length, 11);
    assert.equal(state.rooms.length, 5);
    assert.equal(state.lead, state.teammates.find((x) => x.name === "PlaneoCTO").lane);
    for (const mate of bundle.teammates) {
      const found = state.teammates.find((x) => x.name === mate.name);
      assert.equal(found.mode, "plan");
      assert.equal(found.tool, mate.tool);
      assert.equal(found.role, mate.role);
      assert.ok(!found.projects?.length);
    }
    assert.equal((await preview()).lines.filter((x) => x.does === "add").length, 0);
    console.log("PASS", seed ? "initial state" : "after server restart", "• 3 teams / 11 Plan roles / 0 duplicate additions in preview");
    for (const r of layout.rooms) {
      const saved = room(r.name);
      assert.deepEqual(Object.keys(saved.lanes).sort(), r.members.map(who).sort());
      assert.equal(saved.lead, saved.lanes[who(r.members[0])]);
      assert.deepEqual(saved.project, r.project);
      assert.equal(saved.working, 0);
      console.log("PASS", r.name, "→", r.members[0], r.project?.repo || "");
    }
    const { workflows } = await api("workflows");
    assert.equal(workflows.length, 6);
    const roster = { mates: state.teammates, rooms: state.rooms.map((x) => ({ ...x, members: Object.keys(x.lanes) })), workflows };
    for (const w of workflows) {
      const b = layout.bindings.find((x) => x.workflow === w.name);
      assert.equal(w.room, room(b.room).id);
      assert.equal(w.on, false);
      assert.equal(w.trigger.kind, "manual");
      assert.equal(w.outcomes.pr, false);
      assert.equal(w.limits.perDay, 1);
      assert.equal(w.runs.length, 0);
      assert.deepEqual(workflowChecks(w, roster), []);
      const original = bundle.workflows.find((f) => f.name === w.name);
      const names = (id) => state.teammates.find((t) => t.id === id)?.name || "";
      assert.deepEqual(
        w.steps.map((x) => names(x.mate)),
        original.steps.map((x) => x.mate),
      );
      const planned = workflowTasks(w, names);
      const next = bundle.workflows.find((x) => x.ref === original.outcomes.then);
      assert.equal(w.outcomes.then, next ? workflows.find((x) => x.name === next.name).id : "");
      if (next) assert.equal(next.name.split(" ")[0], w.name.split(" ")[0]);
      const phases = stagesOf(w.steps).map((x) => x.gate?.kind || "report");
      if (original.ref.endsWith("Intake")) assert.deepEqual(phases, ["report", "approve", "report"]);
      else if (original.ref.endsWith("Debrief")) assert.deepEqual(phases, ["report"]);
      else {
        assert.deepEqual(
          planned.map((x) => x.after),
          [[], ["s1"], ["s1"], ["s2", "s3"], ["s4"]],
        );
        assert.deepEqual(phases, ["check", "approve", "report"]);
      }
      console.log("PASS", w.name, "→", next?.name || "stop", "• manual / off / no PR / zero runs");
    }
    // Check the shipped stdio MCP shim on this private loopback server, then remove its discovery file.
    const discovery = join(home, "running.json");
    writeFileSync(discovery, JSON.stringify({ url, pid: process.pid }), { mode: 0o600, flag: "wx" });
    try {
      const requests = [
        {
          method: "initialize",
          params: { protocolVersion: "2025-06-18", clientInfo: { name: "Planeo trial", version: "1" }, capabilities: {} },
        },
        { method: "tools/list" },
        { method: "tools/call", params: { name: "list_teammates", arguments: {} } },
      ];
      const runShim = promisify(execFile);
      const proc = runShim(process.execPath, [outside.shim], { timeout: 15000 });
      proc.child.stdin.end(requests.map((r, id) => JSON.stringify({ jsonrpc: "2.0", id, ...r })).join("\n") + "\n");
      const responses = (await proc).stdout
        .trim()
        .split("\n")
        .map((s) => JSON.parse(s));
      const result = (id) => responses.find((x) => x.id === id).result;
      assert.equal(result(0).serverInfo.name, "friday");
      const tools = result(1).tools.map((x) => x.name);
      assert.equal(tools.length, 8);
      assert.ok(!result(2).isError);
      assert.deepEqual(
        JSON.parse(result(2).content[0].text)
          .teammates.map((x) => x.name)
          .sort(),
        bundle.teammates.map((x) => x.name).sort(),
      );
      console.log("PASS local stdio MCP • 8 tools advertised / read list_teammates returned 11 / no write called");
    } finally {
      unlinkSync(discovery);
    }
    const link = enterLink(url, key);
    const login = await fetch(url + "/api/local/enter", {
      method: "POST",
      headers: { "content-type": "application/json", origin: url },
      body: JSON.stringify({ k: link.split("#k=")[1] }),
    });
    assert.ok(login.ok);
    const cookie = login.headers.get("set-cookie").split(";")[0];
    const page = await fetch(url + "/", { headers: { cookie } });
    assert.ok(page.ok && (await page.text()).includes("Friday"));
    console.log("PASS browser entry and authenticated HTML");
    if (view) {
      console.log("Open this private, short-lived link locally. Do not share it. Ctrl+C to stop.\n" + enterLink(url, key));
      await new Promise((done) => {
        process.once("SIGINT", done);
        process.once("SIGTERM", done);
      });
    }
  } finally {
    await app?.close();
    await kv.close();
    keyServer(url, "");
  }
}
try {
  await run(true, false);
  await run(false, process.argv.includes("--view"));
  if (prepare) writeFileSync(join(root, "planeo-friday-version"), sha + "\n", { flag: "wx", mode: 0o600 });
  console.log("Done. No model runs requested by this script.");
  process.exit(0);
} catch (error) {
  console.error(error);
  process.exit(1);
}
