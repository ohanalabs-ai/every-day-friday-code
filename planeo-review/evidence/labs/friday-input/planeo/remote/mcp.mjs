import { createInterface } from "node:readline";
import { createServer } from "node:http";
import { readFileSync } from "node:fs";
import { privatePath, PilotError } from "../files.mjs";
import { crews } from "../roster.mjs";
import { bridge, gateways, publicRoster } from "./a2a.mjs";
import { stub } from "./stub.mjs";

const [crew, file, port, auth] = process.argv.slice(2);
if (!crews.includes(crew) || !file) throw Error("Use mcp CREW stub|/gateway.json [port /local-bearer-file]");
const mock = file === "stub" ? await stub() : null;
const call = bridge(mock?.routes ?? gateways(file, crew), crew);
const agents = publicRoster.filter((a) => a.crew === crew);
const tools = agents.map((a) => ({
  name: "ask_" + a.name,
  description:
    (mock ? "Fixture. " : "") +
    a.ticket +
    " · " +
    a.agent +
    ". Send only approved synthetic evidence. Reuse conversation for follow-up. Status and cancellation use the last pending task.",
  inputSchema: {
    type: "object",
    additionalProperties: false,
    required: ["conversation", "action"],
    properties: {
      conversation: { type: "string", pattern: "^[a-zA-Z0-9_-]{1,80}$" },
      action: { type: "string", enum: ["send", "new", "get", "cancel"] },
      text: { type: "string", maxLength: 6000 },
    },
  },
}));
async function handle(req) {
  const id = req?.id;
  if (id === undefined) return null;
  const error = (code, message) => ({ jsonrpc: "2.0", id, error: { code, message } });
  if (req.jsonrpc !== "2.0") return error(-32600, "Invalid Request");
  let result;
  if (req.method === "initialize") {
    const v = req.params?.protocolVersion;
    result = {
      protocolVersion: ["2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"].includes(v) ? v : "2025-11-25",
      capabilities: { tools: {} },
      serverInfo: { name: "planeo-" + crew, version: "1.0.0" },
    };
  } else if (req.method === "ping") result = {};
  else if (req.method === "tools/list") result = { tools };
  else if (req.method === "tools/call") {
    const agent = agents.find((a) => "ask_" + a.name === req.params?.name);
    const args = req.params?.arguments;
    if (
      !agent ||
      typeof args?.conversation !== "string" ||
      !/^[a-zA-Z0-9_-]{1,80}$/.test(args.conversation) ||
      !["send", "new", "get", "cancel"].includes(args.action) ||
      Object.keys(args).some((k) => !["conversation", "action", "text"].includes(k))
    )
      return error(-32602, "Unknown tool or invalid arguments");
    try {
      const r = await call({ crew, agent: agent.name, scope: args.conversation, action: args.action, text: args.text });
      result = {
        content: [{ type: "text", text: JSON.stringify(r) }],
        structuredContent: r,
        isError: ["FAILED", "REJECTED", "CANCELED"].includes(r.state),
      };
    } catch (e) {
      result = { isError: true, content: [{ type: "text", text: e instanceof PilotError ? e.message : "Agent unavailable" }] };
    }
  } else return error(-32601, "Method not found");
  return { jsonrpc: "2.0", id, result };
}
async function line(text) {
  try {
    return await handle(JSON.parse(text));
  } catch {
    return { jsonrpc: "2.0", id: null, error: { code: -32700, message: "Invalid JSON" } };
  }
}
if (!port) {
  for await (const input of createInterface({ input: process.stdin })) {
    const value = await line(input);
    if (value) process.stdout.write(JSON.stringify(value) + "\n");
  }
  mock?.close();
} else {
  if (!/^\d{4,5}$/.test(port) || +port > 65535) throw Error("Choose a loopback port.");
  const token = () => readFileSync(privatePath(auth), "utf8").trim();
  if (!/^[A-Za-z0-9_-]{32,256}$/.test(token())) throw Error("Use an independent random local bearer file.");
  createServer(async (req, res) => {
    try {
      if (req.headers.host !== "127.0.0.1:" + port || req.headers.origin || req.url !== "/mcp") return res.writeHead(403).end();
      const key = token();
      if (!/^[A-Za-z0-9_-]{32,256}$/.test(key) || req.headers.authorization !== "Bearer " + key) return res.writeHead(401).end();
      if (req.method !== "POST") return res.writeHead(405, { Allow: "POST" }).end();
      if (!req.headers["content-type"]?.startsWith("application/json")) return res.writeHead(415).end();
      let body = "";
      req.setEncoding("utf8");
      for await (const chunk of req) {
        body += chunk;
        if (body.length > 32000) return res.writeHead(413).end();
      }
      const answer = await line(body);
      if (!answer) return res.writeHead(202).end();
      res.writeHead(200, { "content-type": "application/json", "cache-control": "no-store" }).end(JSON.stringify(answer));
    } catch {
      res.writeHead(400).end();
    }
  }).listen(+port, "127.0.0.1", () => console.error("MCP " + crew + " · http://127.0.0.1:" + port + "/mcp"));
}
