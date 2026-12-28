import { useEffect, useState } from "react";
import { RefreshCw } from "lucide-react";
import type { TeammateView } from "../../teammates.js";
import type { CrewFolders } from "../../crew-folders.js";
import { crews, type Cloud } from "../../cockpit/crew.js";
import type { Lab } from "./common.js";
import { RouteMark } from "./RouteMark.js";

interface Pilot {
  preview: boolean;
  claude?: Cloud;
  codex?: Cloud;
  remote?: unknown;
}
type Snapshot = { mates: TeammateView[]; pilot?: Pilot; elsewhere: boolean };
/** The pilot endpoint is optional. Never infer a route from a role, remote, or non-default account. */
function provider(m: TeammateView, data: Snapshot) {
  if (m.machine || data.elsewhere || data.pilot?.remote || (m.account && m.account !== "default")) return;
  if (m.tool !== "claude" && m.tool !== "codex") return;
  const value = data.pilot?.[m.tool];
  if (value === "Azure" || value === "Google" || value === "AWS") return value;
}
export function FridayActivity({ id }: Lab) {
  const [data, set] = useState<Snapshot>(),
    [error, fail] = useState(false),
    [iteration, refresh] = useState(0);
  const c = crews[id];
  useEffect(() => {
    const controller = new AbortController();
    let timer: number;
    async function read<T>(url: string): Promise<T> {
      const r = await fetch(url, { cache: "no-store", signal: controller.signal, redirect: "error" });
      if (!r.ok) throw Error();
      return r.json();
    }
    async function poll() {
      try {
        const [folders, team] = await Promise.all([
          read<CrewFolders>("/api/teammates/folders"),
          read<{ teammates: TeammateView[]; elsewhere?: unknown }>("/api/teammates"),
        ]);
        const matches = folders.folders.filter((x) => x.name === c.name);
        const mates = matches.length === 1 ? team.teammates.filter((m) => folders.place["mate:" + m.id] === matches[0].id) : [];
        const pilot = mates.length ? await read<Pilot>("/api/planeo/routes").catch(() => undefined) : undefined;
        if (!controller.signal.aborted) {
          set({ mates, pilot, elsewhere: !!team.elsewhere });
          fail(false);
        }
      } catch {
        if (!controller.signal.aborted) {
          set(undefined);
          fail(true);
        }
      } finally {
        if (!controller.signal.aborted) timer = window.setTimeout(poll, 10000);
      }
    }
    void poll();
    return () => {
      controller.abort();
      window.clearTimeout(timer);
    };
  }, [c.name, iteration]);
  return (
    <>
      <section className="pc-panel">
        <div className="pc-bar">
          <h3>Friday activity</h3>
          <div className="pc-inline">
            <span className="pc-meta">
              {data?.pilot?.preview ? "Pilot preview · simulated agents" : "This Friday profile"} · 10 s refresh
            </span>
            <button className="pc-link" aria-label="Refresh activity" onClick={() => refresh(iteration + 1)}>
              <RefreshCw size={16} />
            </button>
          </div>
        </div>
        {error ? (
          <article role="alert">Friday activity is unavailable.</article>
        ) : !data ? (
          <article>Reading Friday…</article>
        ) : !data.mates.length ? (
          <article>
            No matching roster. Open this view in a Friday profile with one crew folder named <b>{c.name}</b>.
          </article>
        ) : (
          <table className="pc-actual">
            <thead>
              <tr>
                <th>Teammate</th>
                <th>State</th>
                <th>Queue</th>
                <th>Turns today</th>
                <th>Tokens today</th>
              </tr>
            </thead>
            <tbody>
              {data.mates.map((m) => {
                const cloud = provider(m, data);
                return (
                  <tr key={m.id}>
                    <td>
                      <div className="pc-person">
                        {(m.tool === "claude" || m.tool === "codex") && (
                          <RouteMark tool={m.tool} cloud={cloud} sample={data.pilot?.preview} />
                        )}
                        <div>
                          <b>{m.name}</b>
                          <small>
                            {m.tool === "claude" ? "Claude Code" : m.tool === "codex" ? "Codex" : m.tool}
                            {cloud ? " · " + cloud : ""}
                          </small>
                        </div>
                      </div>
                    </td>
                    <td>{m.status}</td>
                    <td>{m.queued}</td>
                    <td>{m.usage.today.turns}</td>
                    <td>{m.usage.today.tokens?.toLocaleString() ?? "—"}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        )}
      </section>
      <p className="pc-foot">
        Friday reports these values for the whole teammate. Badges show the configured default route when available. Missing usage is shown
        as a dash.
      </p>
    </>
  );
}
