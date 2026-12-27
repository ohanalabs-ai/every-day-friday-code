import { codeThread } from "../orchestration.js";
import type { SessionState } from "../session/projection.js";

type Seat = { lane: string; m: { name: string; tool: string; folder: string; machine?: string; projects?: string[] } };
export interface HumanTarget {
  lane: string;
  name: string;
  tool: string;
  cwd: string;
  origin: string;
  key: string;
}
const absolute = (s: string) => /^(?:\/|[a-z]:[\\/])/i.test(s) && !/[\x00-\x1f\x7f\u202a-\u202e\u2066-\u2069]/.test(s);

/** Only the local owner can use a manual shell. Never substitute this computer for a sandbox or a remote agent. */
export function humanTargets(s: SessionState, me: string, seats: Seat[], focus: string, away: boolean): HumanTarget[] {
  if (!me || s.ownerId !== me || s.workspaceGone || away || (!s.options.team && !codeThread(s))) return [];
  const found: HumanTarget[] = [];
  const byLane = new Map(seats.map((x) => [x.lane, x.m]));
  const lanes = s.options.team ? [...byLane.keys()] : Object.keys(s.engines);
  for (const lane of lanes) {
    if (focus && lane !== focus) continue;
    const e = s.engines[lane],
      m = byLane.get(lane);
    if (m?.machine || e?.computer || e?.sandbox || (e && (e.hostId !== me || !e.online))) continue;
    if (!e && !m) continue;
    // Unstarted seats can use their own local agent folder. Never guess a repo when no checkout has been confirmed.
    const cwd = e ? e.cwd : m!.folder;
    if (!cwd || !absolute(cwd)) continue;
    const tool = e?.tool || m?.tool || "friday";
    const name = m?.name || s.lanes.find((x) => x.id === lane)?.name || s.mainName || tool;
    const origin = e ? "Agent start directory" : "Agent folder · no active checkout";
    const key = JSON.stringify([s.id, me, lane, cwd, tool, e?.account?.id || "", e?.branch || ""]);
    found.push({ lane, name, tool, cwd, origin, key });
  }
  return found;
}
