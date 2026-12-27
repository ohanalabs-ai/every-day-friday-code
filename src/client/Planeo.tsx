import { useEffect, useState, useSyncExternalStore } from "react";
import { Cloud, Network, ArrowUp, RefreshCw } from "lucide-react";
import type { RouteChoice, RouteView, RemoteAgent, RemoteReply } from "../planeo-routes.js";
import { EngineMark } from "./BrandMarks.js";
import { isLocal } from "./edition.js";
import { pickedMachine } from "./local.js";
import "./planeo.css";

const listeners = new Set<() => void>();
let view: RouteView | null | undefined;
let loading = false;
async function request<T>(what: "routes" | "call", data?: unknown): Promise<T> {
  const r = await fetch("/api/planeo/" + what, {
    credentials: "same-origin",
    cache: "no-store",
    ...(data
      ? { method: "POST", headers: { "content-type": "application/json", "x-planeo-action": "human" }, body: JSON.stringify(data) }
      : {}),
  });
  const value = await r.json();
  if (!r.ok) throw Error(value?.error || "The pilot was unavailable.");
  return value;
}
function notify(next: RouteView | null) {
  view = next;
  for (const fn of listeners) fn();
}
export function refreshRoutes() {
  if (view && !view.preview) void request<RouteView>("routes").then(notify, () => {});
}
function subscribe(fn: () => void) {
  listeners.add(fn);
  return () => {
    listeners.delete(fn);
  };
}
const snapshot = () => view;
export function usePilot() {
  const data = useSyncExternalStore(subscribe, snapshot, () => null);
  useEffect(() => {
    if (!isLocal() || loading || view !== undefined) return;
    loading = true;
    request<RouteView | null>("routes").then(notify, () => {
      loading = false;
    });
  }, []);
  return isLocal() && !pickedMachine() ? data : null;
}
export function Harness({ tool, account, plain = false, size = 17 }: { tool: string; account?: string; plain?: boolean; size?: number }) {
  const pilot = usePilot();
  if (tool !== "claude" && tool !== "codex") return null;
  const cloud = (!account || account === "default") && pilot?.[tool];
  if (!cloud) return plain ? <EngineMark tool={tool} size={size} /> : null;
  const text =
    (pilot?.preview ? "Preview · " : "Configured · ") +
    (tool === "claude" ? "Claude Code" : "Codex") +
    " via " +
    cloud +
    " · credentials unverified";
  return (
    <span className="pl-harness" data-cloud={cloud} title={text} aria-label={text}>
      <EngineMark tool={tool} size={size} />
      <span className="pl-cloud">{cloud}</span>
    </span>
  );
}
export function CrewRoute({ name, tool, account, machine }: { name: string; tool: string; account?: string; machine?: string }) {
  const p = usePilot();
  if (machine || !p) return null;
  if (p.remote)
    return p.remote.some((a) => a.name === name) ? (
      <span className="pl-a2a" title={p.stub ? "Local A2A fixture" : "Remote kagent"}>
        <Network size={11} /> A2A
      </span>
    ) : null;
  return <Harness tool={tool} account={account} />;
}
export function RouteControls({ small = false }: { small?: boolean }) {
  const p = usePilot();
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (!p || p.remote) return null;
  const changed = p.next.mode !== p.active.mode || p.next.useSessionFile !== p.active.useSessionFile;
  async function update(next: RouteChoice) {
    setBusy(true);
    try {
      notify(await request<RouteView>("routes", next));
      setError("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className={"pl-mode" + (small ? " compact" : "")} aria-label="Planeo provider settings">
      <div className="pl-mode-line">
        {!small && (
          <>
            <Cloud size={16} />
            <strong>Planeo</strong>
            <Harness tool="claude" plain size={20} />
            <Harness tool="codex" plain size={20} />
          </>
        )}
        <span>{p.preview ? "Preview" : p.active.mode === "enterprise" ? "Enterprise active" : "Local active"}</span>
        <label title="Uses separate app data on restart">
          <input
            type="checkbox"
            role="switch"
            checked={p.next.mode === "enterprise"}
            disabled={busy}
            onChange={(e) => update({ mode: e.target.checked ? "enterprise" : "local", useSessionFile: false })}
          />
          Enterprise
        </label>
        {p.next.mode === "enterprise" && p.sessionFileAvailable && (
          <label>
            <input
              type="checkbox"
              checked={p.next.useSessionFile}
              disabled={busy}
              onChange={(e) => update({ ...p.next, useSessionFile: e.target.checked })}
            />
            AWS session file
          </label>
        )}
      </div>
      {!small && (
        <div>
          {p.preview ? "Simulated routes only." : "Main accounts · applies on restart. Verify cloud identity before sending a task."}{" "}
          {p.active.mode === "enterprise" ? "Claude via " + p.claude + ", Codex via " + p.codex + "." : ""}
        </div>
      )}
      {changed && (
        <span role="status">
          Restart for {p.next.mode}
          {p.next.useSessionFile ? " with AWS file" : ""}.
        </span>
      )}
      {error && <span role="alert">{error}</span>}
    </section>
  );
}

interface Receipt {
  action: string;
  prompt: string;
  result: RemoteReply;
}
const history = new Map<string, Receipt[]>();
export function RemotePanel({ members, sid, stub, lead }: { members: RemoteAgent[]; sid: string; stub: boolean; lead?: string }) {
  const [name, setName] = useState(lead || "");
  const selected = members.find((m) => m.name === name) ?? members[0];
  const [busy, setBusy] = useState(false);
  const [draft, setDraft] = useState("");
  const [error, setError] = useState("");
  if (!selected)
    return <div className="human-dock pl-remote">Remote pilot · This seat has no approved A2A binding. Select a demo crew.</div>;
  const key = JSON.stringify([sid, selected.crew, selected.name]);
  const turns = history.get(key) ?? [];
  const last = turns.at(-1)?.result;
  const pending = last && ["SUBMITTED", "WORKING", "AUTH_REQUIRED", "INPUT_REQUIRED"].includes(last.state);
  const canSend = !!draft.trim() && !busy && (!pending || last?.state === "INPUT_REQUIRED");
  async function call(action: string) {
    setBusy(true);
    setError("");
    const prompt = action === "send" || action === "new" ? draft : "";
    try {
      const result = await request<RemoteReply>("call", { agent: selected.name, crew: selected.crew, scope: sid, text: prompt, action });
      history.set(key, [...turns, { prompt, action, result }].slice(-12));
      if (prompt) setDraft("");
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="human-dock pl-remote" aria-label="Remote agent">
      <div className="pl-mode-line">
        <span className="pl-a2a">
          <Network size={15} /> A2A 1.0
        </span>
        <strong>{selected.ticket}</strong>
        <select
          aria-label="Remote agent"
          disabled={busy}
          value={selected.name}
          onChange={(e) => {
            setName(e.target.value);
            setDraft("");
            setError("");
          }}
        >
          {members.map((m) => (
            <option key={m.name} value={m.name}>
              {m.name} · {m.agent}
            </option>
          ))}
        </select>
        <small>
          {stub ? "Local fixture" : "Live gateway"} · {selected.crew}
        </small>
      </div>
      <div className="pl-hint">Only send approved synthetic evidence. Review each reply before sharing it with another agent.</div>
      <div className="pl-events" aria-live="polite">
        {!turns.length && (
          <div className="pl-welcome">
            <Network size={25} />
            <h2>{selected.name}</h2>
            <p>
              {selected.ticket === "VOTE-18"
                ? "Explain the voting image finding. No fixes or writes."
                : "Assess the payment image. Propose a checkout-safe review only."}
            </p>
            <button
              onClick={() =>
                setDraft(
                  selected.ticket === "VOTE-18"
                    ? "V2 flags a package without a digest or a scan time. What can we conclude?"
                    : "S2 proposes payment:candidate with no provenance or checkout tests. What should the reviewer request?",
                )
              }
            >
              Use sample evidence
            </button>
          </div>
        )}
        {[...turns].reverse().map(({ prompt, result: r, action }, i) => (
          <div className="pl-event" key={turns.length - i}>
            {prompt && <div className="pl-question">{prompt}</div>}
            <div className="pl-reply">
              <strong>
                {r.agent} · {r.state}
              </strong>
              <div>{r.text}</div>
              <details>
                <summary>
                  Trace · {action} · {r.ticket}
                </summary>
                <code>
                  Context {r.contextId}
                  <br />
                  Task {r.taskId}
                  <br />
                  Message {r.messageId}
                </code>
              </details>
            </div>
          </div>
        ))}
      </div>
      {error && <div role="alert">{error}</div>}
      <div className="pl-mode-line">
        <input
          aria-label="Approved request"
          maxLength={6000}
          value={draft}
          disabled={busy}
          onChange={(e) => setDraft(e.target.value)}
          placeholder={pending ? "Reply to this task" : "Ask " + selected.name + " about " + selected.ticket + "…"}
        />
        <button className="pl-send" disabled={!canSend} onClick={() => call("send")}>
          <ArrowUp size={14} />
          {busy ? "Waiting…" : pending ? "Reply" : "Send"}
        </button>
        {pending ? (
          <>
            <button disabled={busy} onClick={() => call("get")}>
              <RefreshCw size={13} /> Status
            </button>
            <button disabled={busy} onClick={() => call("cancel")}>
              Cancel task
            </button>
          </>
        ) : (
          last && (
            <button disabled={!canSend} onClick={() => call("new")}>
              New context
            </button>
          )
        )}
      </div>
    </section>
  );
}
