import { randomUUID } from "node:crypto";
import { readFileSync } from "node:fs";
import { loadRoster, crews } from "../roster.mjs";
import { privatePath, readPrivate, requirePilot as check, PilotError } from "../files.mjs";

const roster = loadRoster();
const validId = (s) => typeof s === "string" && /^[\w.:@/-]{1,240}$/.test(s);
const done = ["COMPLETED", "CANCELED", "FAILED", "REJECTED"];
const states = [...done, "SUBMITTED", "WORKING", "INPUT_REQUIRED", "AUTH_REQUIRED"];
export const publicRoster = roster.map(({ crew, name, ticket, agent }) => ({ crew, name, ticket, agent }));

// Only the locally installed operator configuration names destinations.
// An agent card, tool argument or returned part cannot redirect a request.
export function gateways(file, only) {
  const conf = readPrivate(file),
    routes = {};
  for (const crew of only ? [only] : crews) {
    const r = conf[crew];
    const lab = r?.kindLab === true;
    if (lab) check(r.origin === "http://127.0.0.1:18943" && r.namespace === "kagent", "Use only the dedicated kind tunnel.");
    check(
      lab ||
        (r && typeof r.origin === "string" && /^https:\/\/[a-z0-9.-]+(:\d+)?$/i.test(r.origin) && !r.origin.includes("example.invalid")),
      "Configure an approved HTTPS gateway origin for this crew.",
    );
    check(/^[a-z][a-z0-9-]{1,61}[a-z0-9]$/.test(r.namespace), "Configure a valid namespace.");
    const path = privatePath(r.bearerFile);
    routes[crew] = {
      prefix: lab ? crew + "-" : "",
      origin: new URL(r.origin).origin,
      namespace: r.namespace,
      headers: () => {
        const token = readFileSync(privatePath(path), "utf8").trim();
        check(/^[A-Za-z0-9._~+\/-]+=*$/.test(token) && token.length < 16384, "Refresh the gateway token file.");
        return { authorization: "Bearer " + token };
      },
    };
  }
  return routes;
}
async function rpc(url, headers, method, params) {
  const id = randomUUID();
  const res = await fetch(url, {
    method: "POST",
    redirect: "error",
    signal: AbortSignal.timeout(60000),
    headers: { ...headers, "content-type": "application/json", accept: "application/json", "A2A-Version": "1.0" },
    body: JSON.stringify({ jsonrpc: "2.0", id, method, params }),
  });
  check(res.ok, "Gateway returned HTTP " + res.status + ". Check the crew grant and endpoint.");
  check(
    res.body && /^application\/json\b/i.test(res.headers.get("content-type") || ""),
    "Expected nonempty A2A JSON. Check the kagent version and route.",
  );
  let length = 0;
  const parts = [];
  for await (const buf of res.body) {
    length += buf.length;
    check(length <= 1048576, "A2A response too large.");
    parts.push(buf);
  }
  let value;
  try {
    value = JSON.parse(Buffer.concat(parts).toString("utf8"));
  } catch {}
  check(
    value && value.jsonrpc === "2.0" && value.id === id && !value.error && value.result,
    "A2A error, empty reply or unrelated request ID.",
  );
  return value.result.task ?? value.result;
}

// In-memory only. A fresh bridge starts fresh conversations. A missed reply
// leaves the message ID available for an explicit retry of the same request.
export function bridge(routes, allowedCrew) {
  const threads = new Map(),
    busy = new Set(),
    pending = new Map();
  return async (input) => {
    const target = roster.find((x) => x.name === input?.agent && x.crew === input?.crew && (!allowedCrew || x.crew === allowedCrew));
    check(target && Object.hasOwn(routes, target.crew), "Agent is outside the selected crew.");
    const { name, crew, ticket, agent } = target;
    const route = routes[crew];
    const { action = "send", text = "", scope = "default" } = input;
    check(validId(scope) && ["send", "get", "cancel", "new"].includes(action), "Invalid action or conversation.");
    const key = JSON.stringify([crew, name, scope]);
    check(!busy.has(key), "Wait for this agent to reply.");
    const last = threads.get(key);
    const open = last && !done.includes(last.state);
    const sending = action === "send" || action === "new";
    if (sending) {
      check(!open || (action === "send" && last.state === "INPUT_REQUIRED"), "The agent has a pending task. Check its status first.");
      check(typeof text === "string" && text.trim() && text.length <= 6000, "Supply 1–6000 characters of approved text.");
    } else check(open, "No pending task in this conversation.");
    const prior = pending.get(key);
    if (prior)
      check(prior.text === text && prior.action === action, "The previous delivery is uncertain. Retry the identical request first.");
    const messageId = prior?.messageId ?? (sending ? randomUUID() : last.messageId);
    const contextId = action === "new" ? undefined : last?.contextId;
    const message = {
      role: "ROLE_USER",
      messageId,
      parts: [{ text: "[" + crew + " / " + ticket + " / " + name + "] Synthetic review only. No writes or tool execution.\n" + text }],
      ...(contextId ? { contextId } : {}),
      ...(open ? { taskId: last.taskId } : {}),
    };
    const url = route.origin + "/agents/" + route.namespace + "/" + (route.prefix ?? "") + agent + "/";
    busy.add(key);
    try {
      const headers = route.headers();
      if (sending) pending.set(key, { messageId, text, action });
      const task = await rpc(
        url,
        headers,
        sending ? "SendMessage" : action === "get" ? "GetTask" : "CancelTask",
        sending ? { message } : { id: last.taskId },
      );
      const state = String(task?.status?.state || "").replace(/^TASK_STATE_/, "");
      check(states.includes(state) && validId(task.id) && validId(task.contextId), "Missing task identity, context or known A2A state.");
      check((!contextId || contextId === task.contextId) && (!open || last.taskId === task.id), "Task or context changed unexpectedly.");
      const artifacts = Array.isArray(task.artifacts) ? task.artifacts : [];
      const answer = [...artifacts, task.status.message]
        .flatMap((a) => (Array.isArray(a?.parts) ? a.parts : []))
        .filter((p) => typeof p?.text === "string")
        .map((p) => p.text)
        .join("\n")
        .trim();
      check(state !== "COMPLETED" || answer, "Completed task has no text evidence.");
      const result = {
        agent: name,
        ticket,
        messageId,
        contextId: task.contextId,
        taskId: task.id,
        state,
        text: answer.slice(0, 16000) || (state === "AUTH_REQUIRED" ? "Renew the scoped gateway grant outside the chat." : state),
      };
      threads.set(key, result);
      pending.delete(key);
      return result;
    } catch (e) {
      if (e instanceof PilotError) throw e;
      throw new PilotError("Gateway unavailable or response invalid. Check connectivity. No automatic retry.");
    } finally {
      busy.delete(key);
    }
  };
}
