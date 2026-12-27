import test from "node:test";
import assert from "node:assert/strict";
import { createServer } from "node:http";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { createInterface } from "node:readline";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
const source = (name: string) => import(pathToFileURL(join(process.cwd(), "planeo", name + ".mjs")).href);
const { bridge, publicRoster } = await source("remote/a2a");
const { stub } = await source("remote/stub");
const vote = { agent: "VotePrincipal", crew: "demo-website", text: "V2" };
test("each crew has five routable agents and separate task contexts", async (t) => {
  const mock = await stub();
  t.after(() => {
    mock.close();
  });
  const call = bridge(mock.routes);
  assert.equal(publicRoster.length, 10);
  const seen = new Set();
  for (const { crew, name, ticket } of publicRoster) {
    const answer = await call({ crew, agent: name, text: "Scope" });
    assert.equal(answer.state, "COMPLETED");
    assert.ok(answer.text.includes(ticket));
    seen.add(answer.contextId);
  }
  assert.equal(seen.size, 10);
  await assert.rejects(call({ ...vote, agent: "ShopDE" }), /outside/);
  await assert.rejects(call({ ...vote, text: " " }), /characters/);
});
test("A2A 1.0 keeps pending task IDs, resumes input and separates new contexts", async (t) => {
  const mock = await stub();
  t.after(() => {
    mock.close();
  });
  const call = bridge(mock.routes, "demo-website");
  const ask = await call({ ...vote, text: "/ask" });
  assert.equal(ask.state, "INPUT_REQUIRED");
  const answer = await call(vote);
  assert.equal(answer.contextId, ask.contextId);
  assert.equal(answer.taskId, ask.taskId);
  assert.notEqual(answer.messageId, ask.messageId);
  const fresh = await call({ ...vote, action: "new", text: "/wait" });
  assert.notEqual(fresh.contextId, answer.contextId);
  assert.equal((await call({ ...vote, action: "get" })).state, "WORKING");
  await assert.rejects(call(vote), /pending/);
  assert.equal((await call({ ...vote, action: "cancel" })).state, "CANCELED");
  await assert.rejects(call({ ...vote, action: "get" }), /No pending/);
  await assert.rejects(call({ ...vote, crew: "demo-presentation", agent: "ShopDE" }), /outside/);
});
test("empty 200, wrong RPC ID, incomplete evidence and changed contexts cannot masquerade as success", async (t) => {
  const ids: string[] = [];
  const server = createServer(async (req, res) => {
    let body = "";
    for await (const chunk of req) body += chunk;
    const { id, params, method } = JSON.parse(body);
    assert.equal(method, "SendMessage");
    assert.equal(req.headers["a2a-version"], "1.0");
    assert.equal(req.url, "/agents/demo-website-lab/principal-engineer/");
    ids.push(params.message.messageId);
    res.setHeader("Content-Type", "application/json");
    if (ids.length === 1) return res.end();
    res.end(
      JSON.stringify({
        jsonrpc: "2.0",
        id: ids.length === 2 ? "wrong" : id,
        result: {
          task: {
            id: "task",
            contextId: ids.length === 5 ? "other" : "same",
            status: { state: "TASK_STATE_COMPLETED" },
            artifacts: ids.length === 3 ? [] : [{ parts: [{ text: "V2" }] }],
          },
        },
      }),
    );
  });
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  t.after(() => {
    server.close();
  });
  const address = server.address();
  assert.ok(address && typeof address === "object");
  const call = bridge({
    "demo-website": { namespace: "demo-website-lab", origin: "http://127.0.0.1:" + address.port, headers: () => ({}) },
  });
  await assert.rejects(call(vote), /empty/);
  await assert.rejects(call({ ...vote, text: "different" }), /uncertain/);
  await assert.rejects(call(vote), /unrelated/);
  await assert.rejects(call(vote), /evidence/);
  assert.equal((await call(vote)).text, "V2");
  assert.equal(new Set(ids).size, 1);
  await assert.rejects(call(vote), /context changed/);
});
test("MCP over stdio lists one crew, rejects other crews and returns A2A evidence", async (t) => {
  const proc = spawn(process.execPath, ["planeo/remote/mcp.mjs", "demo-website", "stub"], { stdio: "pipe" });
  t.after(() => {
    proc.kill();
  });
  const lines = createInterface({ input: proc.stdout })[Symbol.asyncIterator]();
  let id = 0;
  async function call(method: string, params: unknown = {}) {
    proc.stdin.write(JSON.stringify({ jsonrpc: "2.0", id: ++id, method, params }) + "\n");
    const line = await lines.next();
    assert.ok(!line.done);
    return JSON.parse(line.value);
  }
  assert.ok((await call("initialize")).result.capabilities.tools);
  const tools = (await call("tools/list")).result.tools;
  assert.equal(tools.length, 5);
  const ask = (name: string) => call("tools/call", { name, arguments: { conversation: "vote", action: "send", text: "V2" } });
  assert.equal((await ask("ask_ShopDE")).error.code, -32602);
  const r = (await ask("ask_VotePrincipal")).result;
  assert.equal(r.structuredContent.ticket, "VOTE-18");
  assert.equal(r.structuredContent.contextId, (await ask("ask_VotePrincipal")).result.structuredContent.contextId);
  proc.stdin.end();
});

test("HTTP MCP binds loopback and rejects browsers and missing bearer", { skip: process.platform === "win32" }, async (t) => {
  const { mkdtempSync, writeFileSync, rmSync } = await import("node:fs");
  const { tmpdir } = await import("node:os");
  const { randomBytes } = await import("node:crypto");
  const folder = mkdtempSync(join(tmpdir(), "planeo-local-"));
  const bearer = randomBytes(32).toString("hex");
  const file = join(folder, "local");
  writeFileSync(file, bearer, { mode: 0o600 });
  const server = createServer();
  server.listen(0, "127.0.0.1");
  await once(server, "listening");
  const a = server.address();
  assert.ok(a && typeof a === "object");
  server.close();
  await once(server, "close");
  const proc = spawn(process.execPath, ["planeo/remote/mcp.mjs", "demo-presentation", "stub", String(a.port), file], { stdio: "pipe" });
  t.after(() => {
    proc.kill();
    rmSync(folder, { recursive: true, force: true });
  });
  await once(proc.stderr, "data");
  const rpc = (headers: Record<string, string>, method = "tools/list", params: unknown = {}) =>
    fetch("http://127.0.0.1:" + a.port + "/mcp", {
      method: "POST",
      headers: { "content-type": "application/json", ...headers },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method, params }),
    });
  const auth = { authorization: "Bearer " + bearer };
  assert.equal((await rpc({})).status, 401);
  assert.equal((await rpc({ ...auth, Origin: "https://example.invalid" })).status, 403);
  const result = await (await rpc(auth)).json();
  assert.equal(result.result.tools.length, 5);
  const answer = await (
    await rpc(auth, "tools/call", { name: "ask_ShopDE", arguments: { conversation: "sample", action: "send", text: "S2" } })
  ).json();
  assert.equal(answer.result.structuredContent.state, "COMPLETED");
  assert.equal(answer.result.structuredContent.ticket, "SHOP-42");
  assert.ok(!JSON.stringify(answer).includes(bearer));
});
