import { CircleCheck, CircleDashed, Activity, UserRound, Clock3 } from "lucide-react";
import { crews, roles, type Crew, type Run, type Role, type Event, type Task } from "../../cockpit/crew.js";
import { RouteMark } from "./RouteMark.js";
export type Lab = {
  id: Crew;
  run: Run;
  tasks: Task[];
  enterprise: boolean;
  dispatch: (event: Event) => void;
  go: (view: string) => void;
};
export function Agent({
  id,
  role,
  enterprise,
  large = false,
  detail = false,
}: Pick<Lab, "id" | "enterprise"> & { role: Role; large?: boolean; detail?: boolean }) {
  const { tool, cloud } = roles[role];
  return (
    <div className="pc-person">
      <RouteMark tool={tool} cloud={enterprise ? cloud : undefined} large={large} sample />
      <div>
        <strong>{crews[id].prefix + role}</strong>
        <small>
          {detail ? (tool === "claude" ? "Claude Code" : "Codex") + (enterprise ? " · " + cloud : " · Direct") : roles[role].role}
        </small>
      </div>
    </div>
  );
}
export function Status({ state }: { state: string }) {
  const Icon =
    state === "Done"
      ? CircleCheck
      : state === "Running"
        ? Activity
        : state === "Review"
          ? UserRound
          : state === "Queued"
            ? CircleDashed
            : Clock3;
  return (
    <span className="pc-status" data-state={state}>
      <Icon size={13} />
      {state}
    </span>
  );
}
