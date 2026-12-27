import { RouteControls, Harness, RemotePanel, usePilot } from "./Planeo.js";
import { lazy, Suspense, useEffect, useState } from "react";
import type { SessionState } from "../session/projection.js";
import { driverLane } from "../orchestration.js";
import { currentMachine } from "./local.js";
import { matesIn, team, useTeamVersion } from "./Teammates.js";
import { hereTerminalApi, onScreenDrop } from "./remoteTerminal.js";
import { humanTargets } from "./human-target.js";
import "./human-terminal.css";

const Pane = lazy(() => import("./Terminal.js").then((m) => ({ default: m.HumanPane })));
// IDs live in this page. Hiding a pane leaves its shell attached to the same local connection.
const sessions = new Map<string, string>();
const fresh = () => "human-" + crypto.randomUUID();

export function HumanTerminal({ state, me, focus }: { state: SessionState; me: string; focus: string }) {
  useTeamVersion();
  const pilot = usePilot();
  const seats = state.options.team ? matesIn(state.id) : [];
  const away = !!currentMachine() || !!(state.options.team && (team as { elsewhere?: string } | null)?.elsewhere);
  const targets = humanTargets(state, me, seats, focus, away);
  const [chosen, choose] = useState("");
  const [visible, show] = useState("");
  const [notice, say] = useState("");
  const suggested = state.options.team ? state.lead : driverLane(state);
  const target = targets.find((t) => t.lane === chosen) ?? targets.find((t) => t.lane === suggested) ?? targets[0];
  const key = target?.key;
  const id = key && sessions.get(key);
  const open = !!id && visible === key;
  useEffect(() => {
    show("");
    say("");
  }, [key]);
  useEffect(() => {
    if (!id || !key) return;
    const close = (msg: string) => {
      if (sessions.get(key) === id) sessions.delete(key);
      show("");
      say(msg);
    };
    const off = hereTerminalApi().onExit((who) => {
      if (who === id) close("Shell ended");
    });
    const drop = onScreenDrop(() => close("Connection lost. Open a new shell."));
    return () => {
      off();
      drop();
    };
  }, [id, key]);
  if (pilot === undefined || away) return null;
  if (pilot?.remote) {
    const visible = seats.filter((s) => !s.m.machine && (!focus || s.lane === focus));
    const members = pilot.remote.filter((a) => visible.some((x) => x.m.name === a.name));
    return (
      <RemotePanel
        key={state.id + ":" + focus}
        members={members}
        sid={state.id}
        stub={!!pilot.stub}
        lead={visible.find((x) => x.lane === suggested)?.m.name}
      />
    );
  }
  if (!target) return null;
  const toggle = () => {
    if (open) return show("");
    if (!sessions.has(target.key)) sessions.set(target.key, fresh());
    say("");
    show(target.key);
  };
  return (
    <section className={"human-dock" + (open ? " expanded" : "")} aria-label="Manual terminal">
      <div className="human-line">
        <Harness tool={target.tool} account={state.engines[target.lane]?.account?.id} plain />
        <button className="human-open" type="button" onClick={toggle} aria-expanded={open}>
          <span aria-hidden="true">&gt;_</span> {open ? "Hide terminal" : id ? "Resume terminal" : "Human terminal"}
        </button>
        {targets.length > 1 ? (
          <select
            aria-label="Terminal agent"
            value={target.lane}
            onChange={(e) => {
              show("");
              choose(e.target.value);
            }}
          >
            {targets.map((t) => (
              <option key={t.lane} value={t.lane}>
                {t.name} · {t.tool}
              </option>
            ))}
          </select>
        ) : (
          <strong>
            {target.name} · {target.tool}
          </strong>
        )}
        <span title={target.origin + " · " + target.cwd} className="human-path">
          {target.cwd}
        </span>
        <RouteControls small />
        {notice && <span role="status">{notice}</span>}
        {open && (
          <button
            type="button"
            onClick={() => {
              if (!window.confirm("End the human shell for " + target.name + "? Running commands can stop.")) return;
              sessions.delete(target.key);
              show("");
              void import("./Terminal.js").then((m) => m.endHumanPane(id));
            }}
          >
            End shell
          </button>
        )}
      </div>
      {open && (
        <div className="human-body">
          <div className="human-note">Local user shell · {target.origin} · You type and run commands. No output sent to chat.</div>
          <Suspense fallback={<span>Opening terminal…</span>}>
            <Pane key={id} id={id} cwd={target.cwd} />
          </Suspense>
        </div>
      )}
    </section>
  );
}
