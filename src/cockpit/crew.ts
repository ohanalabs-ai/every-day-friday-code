import { workflowTasks, type WorkflowStep } from "../team-workflow-model.js";

export type Crew = "vote" | "shop";
export type Cloud = "AWS" | "Azure" | "Google";
export const crews = {
  vote: {
    name: "demo-website",
    prefix: "Vote",
    ticket: "VOTE-18",
    repo: "docker-voting-app-example",
    policy: "Explain only",
    goal: "Explain the voting image finding",
    env: "demo-1",
    workload: "vote",
    question: "How does a vote reach the results page?",
    path: ["Vote", "Redis", "Worker", "PostgreSQL", "Result"],
    kinds: ["Python", "Queue", ".NET", "Database", "Node.js"],
    links: ["Enqueue", "Consume", "Persist", "Read"],
    source: "V1",
    scan: "V2",
    trace: "The workload reports ready with the tag vote:demo.",
    unknown: "The image digest, SBOM, scan time and build revision are missing.",
    decision: "Readiness does not establish which package is deployed. Exposure remains unknown.",
  },
  shop: {
    name: "demo-presentation",
    prefix: "Shop",
    ticket: "SHOP-42",
    repo: "demo-boutique-gitops",
    policy: "Proposal only",
    goal: "Review the payment image proposal",
    env: "demo-2",
    workload: "payment",
    question: "Where does the payment review stop?",
    path: ["GitOps", "Payment", "Image tag", "Proposal", "Review"],
    kinds: ["Repository", "Workload", "Reference", "Text", "Human"],
    links: ["Defines", "Uses", "Assess", "Submit"],
    source: "S1",
    scan: "S2",
    trace: "The sample GitOps manifest references payment:demo.",
    unknown: "Image provenance and checkout contract evidence are missing. App repository access is pending.",
    decision: "Keep checkout unchanged. Hold the payment update until provenance and checkout tests are available.",
  },
} as const;
export const roles = {
  DE: { role: "Distinguished Engineer", tool: "codex", cloud: "Azure" },
  Principal: { role: "Principal Engineer", tool: "claude", cloud: "AWS" },
  K8s: { role: "Kubernetes Engineer", tool: "claude", cloud: "Google" },
  Docker: { role: "Container Engineer", tool: "codex", cloud: "Azure" },
  GitHub: { role: "GitHub Engineer", tool: "codex", cloud: "Azure" },
} as const;
export type Role = keyof typeof roles;
export const roster = Object.keys(roles) as Role[];
export type RecordEdge = { from: string; to: string; relation: string; source: string; position: number };
export function edges(id: Crew): RecordEdge[] {
  const c = crews[id];
  return c.links.map((relation, i) => ({
    from: c.path[i],
    to: c.path[i + 1],
    relation,
    source: id === "vote" ? "Architecture sample" : i < 2 ? c.source : c.scan,
    position: i,
  }));
}
export function facts(id: Crew) {
  const c = crews[id];
  return [
    { ref: c.source, agent: "K8s", kind: "Observed", text: c.trace },
    { ref: c.scan, agent: "Docker", kind: "Evidence gap", text: c.unknown },
    { ref: c.source + " + " + c.scan, agent: "Principal", kind: "Inference", text: c.decision },
  ] as const;
}

/** Use Friday's planner for handoffs. The last stage stays a human gate, never a board task assigned to an agent. */
export function plan(id: Crew) {
  const c = crews[id];
  const work: [Role, number, string, string][] = [
    ["DE", 0, "Scope the request", c.policy + " · " + c.ticket + " · " + c.repo],
    ["Principal", 1, "Split the investigation", "Two parallel checks assigned to " + c.prefix + "K8s and " + c.prefix + "Docker."],
    ["K8s", 2, "Trace the workload", c.trace],
    ["Docker", 2, "Check image evidence", c.unknown],
    [
      "GitHub",
      3,
      "Verify the source trail",
      id === "vote"
        ? "No build revision links the sample to a source commit."
        : "Only GitOps is in scope. The application repo is pending.",
    ],
    ["Principal", 4, id === "vote" ? "Explain the evidence" : "Draft the proposal", c.decision],
    [
      "DE",
      5,
      "Prepare the handoff",
      id === "vote"
        ? "Send the explanation for acknowledgment. No repair or PR."
        : "Request a human review of the text. No changes or deployment.",
    ],
  ];
  const steps: WorkflowStep[] = work.map(([mate, col, does], i) => ({ mate: c.prefix + mate, col, does, id: "t" + i, owns: [] }));
  steps.push({ id: "human", kind: "approve", col: 6, mate: "", does: "Human review", owns: [] });
  const tasks = workflowTasks({ name: c.ticket, steps, outcomes: { pr: false, then: "", brief: true, notify: false } }, (x) => x, c.goal);
  return tasks.map((task, i) => ({ ...task, role: work[i][0], stage: work[i][1], report: work[i][3] }));
}
export type Task = ReturnType<typeof plan>[number];
export type Review = { reviewer: string; decision?: "acknowledged" | "changes" };
export type Run = { stage: number; review?: Review };
export const gate = 6;
export type Event = { type: "next" | "restart" } | { type: "assign"; name: string } | { type: "acknowledged" | "changes" };
export function advance(run: Run, event: Event): Run {
  if (event.type === "restart") return { stage: 0 };
  if (event.type === "next") return run.stage < gate ? { stage: run.stage + 1 } : run;
  if (run.stage !== gate || run.review?.decision) return run;
  if (event.type === "assign") {
    const name = event.name.trim();
    if (!/^[a-z\d](?:[a-z\d-]{0,37}[a-z\d])?$/i.test(name) || /bot$|^PlaneoCTO$|^(Vote|Shop)(DE|Principal|K8s|Docker|GitHub)$/i.test(name))
      return run;
    return { stage: gate, review: { reviewer: name } };
  }
  if (!run.review || (event.type !== "changes" && event.type !== "acknowledged")) return run;
  return { ...run, review: { ...run.review, decision: event.type } };
}
export const stateOf = (task: Task, run: Run) => (task.stage < run.stage ? "Done" : task.stage === run.stage ? "Running" : "Queued");
