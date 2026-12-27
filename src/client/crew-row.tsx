import { CrewRoute, usePilot } from "./Planeo.js";
import { useEffect, useState } from "react";
import { Icon } from "./icons.js";
import { MateLast, useMateUnread } from "./MateLast.js";
import { clockOf } from "./team-api.js";
import type { TeammateView } from "../teammates.js";

/**
 * What a crew mate's two-line row says beside its face (Arun, 2026-12-26: "a grok bot inspired side bar"): its name, its job in a
 * small chip and when it last spoke, or "Needs you" in the time's place; under it, what it asks, the step it is on, or its last
 * words, with a blue dot while they are unread. Compact keeps the one line of 2026-11-28.
 */
export function MateLines({ m, role, tone, line, active, screen }: { m: TeammateView; role: string; tone: "amber" | "live" | "red" | null; line: string; active: boolean; screen: React.ReactNode }) {
  const unread = useMateUnread(m, active);
  const pilot=usePilot();
  const remote=pilot?.remote?.find(a=>a.name===m.name);
  return (
    <span className="oss-crew-text" data-unread={(unread && !tone) || undefined}>
      <span className="oss-crew-top">
        <b>{m.name}</b>
        <CrewRoute name={m.name} tool={m.tool} account={m.account} machine={m.machine}/>
        {role && <span className="crew-role">{role}</span>}
        {screen}
        {tone === "amber" ? <span className="crew-when s-amber">Needs you</span> : tone === "live" ? null : m.saidAt ? <span className="crew-when">{rowTime(m.saidAt)}</span> : null}
      </span>
      <span className="crew-two">
        {/* Nothing said yet: what it is up for, so the row isn't half empty. */}
        {pilot?.preview ? <span className="crew-one-line">{remote ? remote.ticket+" · "+remote.agent : pilot.remote ? "Human-approved briefs only" : "Preview · "+m.tool}</span> : !tone && !m.said ? <span className="crew-one-line">{line}</span> : <MateLast m={m} tone={tone} line={line} active={active} full />}
      </span>
    </span>
  );
}

/** On a face alone: amber waits on you, a ring works, blue has something new. */
export function FaceMark({ m, active }: { m: TeammateView; active: boolean }) {
  const unread = useMateUnread(m, active);
  const s = m.status === "waiting" ? "ask" : m.status === "stopped" ? "stopped" : m.status === "working" ? "work" : unread ? "new" : null;
  return s ? <span className="crew-face-mark" data-s={s} aria-hidden="true" /> : null;
}

/** "9:12 AM" today, "Fri" this week, "Dec 3" before that. */
export function rowTime(ts: number, now = Date.now()): string {
  const d = new Date(ts);
  if (d.toDateString() === new Date(now).toDateString()) return clockOf(ts);
  return now - ts < 6 * 86_400_000 ? d.toLocaleDateString([], { weekday: "short" }) : d.toLocaleDateString([], { month: "short", day: "numeric" });
}

/** The mates kept out of the list, by id, in this browser: they go on working, and are a press away at the foot. */
const HIDDEN = "friday.crew.hidden";
export function useCrewHidden(): [Set<string>, (id: string, on: boolean) => void] {
  const [ids, set] = useState<Set<string>>(() => {
    try {
      const v = JSON.parse(localStorage.getItem(HIDDEN) ?? "[]") as unknown;
      return new Set(Array.isArray(v) ? v.filter((x): x is string => typeof x === "string") : []);
    } catch {
      return new Set();
    }
  });
  const change = (id: string, on: boolean) => {
    const next = new Set(ids);
    if (on) next.add(id);
    else next.delete(id);
    set(next);
    try {
      localStorage.setItem(HIDDEN, JSON.stringify([...next]));
    } catch {
      // Private mode: hidden for now only.
    }
  };
  return [ids, change];
}

/** The list's foot: the hidden ones, opened in place; nothing when none are. */
export function CrewFoot({ hidden, needs, open, onOpen }: { hidden: number; /** One of the hidden asks something: said here, so nothing waits unseen. */ needs: boolean; open: boolean; onOpen: () => void }) {
  if (!hidden) return null;
  return (
    <div className="crew-foot">
      <button type="button" className="crew-foot-hidden" aria-expanded={open} onClick={onOpen}>
        <span>Hidden</span>
        {needs && <span className="crew-team-chip s-amber">Needs you</span>}
        <span className="crew-foot-n">{hidden}</span>
        <Icon name="chevronRight" size={13} className={open ? "rotate-90" : ""} />
      </button>
    </div>
  );
}

/** Narrowed to the faces while they are all that shows, and back to the person's own width after. */
export function useFacesWidth(on: boolean, narrow: (on: boolean) => void): void {
  useEffect(() => {
    if (!on) return;
    narrow(true);
    return () => narrow(false);
  }, [on]); // eslint-disable-line react-hooks/exhaustive-deps
}
