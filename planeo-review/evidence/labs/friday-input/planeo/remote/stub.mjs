import { createServer } from "node:http";
import { randomUUID } from "node:crypto";
import { loadRoster, crews } from "../roster.mjs";

// Local protocol fixture. No simulated result is presented as a provider answer.
export async function stub() {
  const agents = loadRoster(),
    tasks = new Map(),
    replies = new Map();
  const server = createServer(async (req, res) => {
    const target = agents.find((x) => req.url === "/agents/" + x.namespace + "/" + x.agent + "/");
    if (!target || req.method !== "POST" || req.headers["a2a-version"] !== "1.0") {
      res.writeHead(404).end();
      return;
    }
    try {
      let line = "";
      for await (const chunk of req) {
        line += chunk;
        if (line.length > 50000) throw Error();
      }
      const { id, method, params } = JSON.parse(line);
      const send = (task) => {
        res.writeHead(200, { "content-type": "application/json" });
        res.end(JSON.stringify({ jsonrpc: "2.0", id, result: { task } }));
      };
      const m = params.message;
      if (method !== "SendMessage") {
        const task = tasks.get(params.id);
        if (!task || !["GetTask", "CancelTask"].includes(method)) throw Error();
        if (method === "CancelTask") task.status = { state: "TASK_STATE_CANCELED" };
        return send(task);
      }
      if (m.role !== "ROLE_USER" || !m.messageId || !m.parts[0]?.text) throw Error();
      if (replies.has(m.messageId)) return send(replies.get(m.messageId));
      const text = m.parts[0].text;
      const state = text.endsWith("/wait") ? "WORKING" : text.endsWith("/ask") ? "INPUT_REQUIRED" : "COMPLETED";
      const answer =
        "[Fixture] " +
        target.ticket +
        " · " +
        target.name +
        " · " +
        (state === "INPUT_REQUIRED"
          ? "What evidence can you share?"
          : state === "WORKING"
            ? "Waiting for status or cancellation."
            : (m.contextId ? "Follow-up received. " : "Request received. ") +
              (target.ticket === "VOTE-18"
                ? "V2 lacks a digest and scan time. Explain only."
                : "S2 lacks provenance and checkout tests. Human review required."));
      const task = { id: m.taskId || randomUUID(), contextId: m.contextId || randomUUID(), status: { state: "TASK_STATE_" + state } };
      const parts = [{ text: answer }];
      if (state === "COMPLETED") task.artifacts = [{ parts }];
      else task.status.message = { parts };
      tasks.set(task.id, task);
      replies.set(m.messageId, task);
      send(task);
    } catch {
      res.writeHead(400).end();
    }
  });
  await new Promise((ok, fail) => server.on("error", fail).listen(0, "127.0.0.1", ok));
  const routes = Object.fromEntries(
    crews.map((crew) => [
      crew,
      {
        origin: "http://127.0.0.1:" + server.address().port,
        namespace: agents.find((a) => a.crew === crew).namespace,
        headers: () => ({}),
      },
    ]),
  );
  return { routes, close: () => server.close() };
}
