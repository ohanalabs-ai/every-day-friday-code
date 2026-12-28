import { useState } from "react";
import {
  ArrowRight,
  ArrowDown,
  Check,
  ChevronRight,
  FileText,
  GitPullRequest,
  LockKeyhole,
  UserRound,
  Workflow,
  ListChecks,
  TriangleAlert,
} from "lucide-react";
import { crews, roles, roster, stateOf, gate, advance, type Role } from "../../cockpit/crew.js";
import { Agent, Status, type Lab } from "./common.js";
import { RequestReviewer } from "../PrFlow.js";

export function Execution(lab: Lab) {
  const { tasks, id, run, enterprise } = lab,
    c = crews[id];
  const [focus, select] = useState<Role>("K8s");
  const current = tasks.filter((t) => t.stage <= run.stage);
  const selected = tasks.filter((t) => t.role === focus);
  const task = selected.filter((t) => t.stage <= run.stage).at(-1) ?? selected[0];
  return (
    <>
      <div className="pc-routes">
        {(["Principal", "K8s", "Docker"] as Role[]).map((role) => (
          <button key={role} aria-pressed={focus === role} className="pc-panel pc-seat" onClick={() => select(role)}>
            <Agent {...lab} role={role} large detail />
            <div className="pc-between">
              <span>{roles[role].role}</span>
              <ChevronRight size={16} />
            </div>
          </button>
        ))}
      </div>
      <div className="pc-split">
        <section className="pc-panel">
          <div className="pc-bar">
            <h3>Execution log</h3>
            <span className="pc-meta">Workflow replay</span>
          </div>
          <div className="pc-feed">
            {[...current].reverse().map((t) => (
              <button key={t.id} aria-pressed={focus === t.role} onClick={() => select(t.role)}>
                <span className="pc-mono">{t.id.toUpperCase()}</span>
                <Agent {...lab} role={t.role} detail />
                <div className="pc-result">
                  <strong>{t.title}</strong>
                  <small>{t.stage < run.stage ? t.report : "Following the workspace brief"}</small>
                </div>
                <Status state={stateOf(t, run)} />
              </button>
            ))}
          </div>
          {run.stage === gate && (
            <button className="pc-cta" onClick={() => lab.go("review")}>
              Open human review <ArrowRight size={16} />
            </button>
          )}
        </section>
        <section className="pc-panel pc-detail">
          <div className="pc-bar">
            <h3>Agent inspector</h3>
            <span className="pc-mono">{task.id.toUpperCase()}</span>
          </div>
          <Agent id={id} enterprise={enterprise} role={focus} large />
          <dl>
            <dt>Harness</dt>
            <dd>{roles[focus].tool === "claude" ? "Claude Code" : "Codex"}</dd>
            <dt>Sample route</dt>
            <dd>
              {!enterprise
                ? "Direct"
                : roles[focus].cloud === "AWS"
                  ? "AWS Bedrock"
                  : roles[focus].cloud === "Google"
                    ? "Google Vertex AI"
                    : "Azure OpenAI"}
            </dd>
            <dt>Waiting on</dt>
            <dd>{task.after.filter((x) => tasks.some((t) => t.id === x && t.stage >= run.stage)).join(" + ") || "Nothing"}</dd>
          </dl>
          <div className="pc-note">
            <b>Assigned work</b>
            <p>
              {task.title} · {c.policy}.
            </p>
            {task.stage < run.stage && <p>{task.report}</p>}
          </div>
          <button className="pc-link" onClick={() => lab.go("tree")}>
            View delegation <ArrowRight size={15} />
          </button>
        </section>
      </div>
      <p className="pc-foot">Sample per-seat routes illustrate hierarchy and handoffs. No provider credentials are used.</p>
    </>
  );
}

export function Tree(lab: Lab) {
  const { id, tasks, run } = lab;
  function box(role: Role) {
    const owned = tasks.filter((t) => t.role === role),
      active = owned.find((t) => t.stage >= run.stage) ?? owned.at(-1)!;
    return (
      <button className="pc-panel pc-node" onClick={() => lab.go("tasks")} key={role}>
        <Agent {...lab} role={role} />
        <div className="pc-between">
          <span className="pc-mono">{owned.map((x) => x.id.toUpperCase()).join(" · ")}</span>
          <Status state={stateOf(active, run)} />
        </div>
      </button>
    );
  }
  return (
    <section className="pc-panel pc-tree">
      <div className="pc-bar">
        <h3>
          <Workflow size={18} /> Delegation tree
        </h3>
        <span className="pc-meta">5 agents · 1 human checkpoint</span>
      </div>
      <div className="pc-dots">
        <div className="pc-topline">
          {box("DE")}
          <span className="pc-side-note">Crew lead · {crews[id].name}</span>
        </div>
        <div className="pc-stem">
          <ArrowDown size={15} />
        </div>
        <div className="pc-topline">
          {box("Principal")}
          <span className="pc-side-note">Workspace owner · 3 specialists</span>
        </div>
        <div className="pc-branches">
          <i />
          <i />
          <i />
        </div>
        <div className="pc-leaves">{roster.slice(2).map(box)}</div>
        <div className="pc-rule">
          <span>S3 + S4</span>
          <ArrowRight size={14} />
          S5
          <ArrowRight size={14} />
          Principal
          <ArrowRight size={14} />
          DE
          <ArrowRight size={14} />
          <button className="pc-link" onClick={() => lab.go("review")}>
            <UserRound size={15} /> Human review
          </button>
        </div>
      </div>
    </section>
  );
}

export function Board(lab: Lab) {
  const { tasks, run, id } = lab;
  const [chosen, pick] = useState("s3");
  const task = tasks.find((t) => t.id === chosen)!;
  return (
    <>
      <div className="pc-board">
        {["Queued", "Running", "Review", "Done"].map((state) => {
          const cards = tasks.filter((t) => stateOf(t, run) === state);
          const human = state === (run.review?.decision === "acknowledged" ? "Done" : run.stage === gate ? "Review" : "Queued");
          return (
            <section key={state}>
              <div className="pc-between">
                <Status state={state} />
                <span className="pc-count">{cards.length + Number(human)}</span>
              </div>
              {cards.map((t) => (
                <button key={t.id} className="pc-panel pc-card" aria-pressed={chosen === t.id} onClick={() => pick(t.id)}>
                  <span className="pc-mono">
                    {crews[id].ticket} / {t.id.toUpperCase()}
                  </span>
                  <strong>{t.title}</strong>
                  <Agent {...lab} role={t.role} detail />
                </button>
              ))}
              {human && (
                <button className="pc-panel pc-card pc-human" onClick={() => lab.go("review")}>
                  <span className="pc-mono">HUMAN CHECKPOINT</span>
                  <strong>{id === "shop" ? "Review proposal" : "Read the explanation"}</strong>
                  <span className="pc-inline">
                    <UserRound size={17} />
                    {run.review?.reviewer ?? "Unassigned"}
                  </span>
                  <small>{run.review?.decision ?? (run.stage === gate ? "Ready for review" : "Waiting on S7")}</small>
                </button>
              )}
              {!cards.length && !human && <div className="pc-empty">{state === "Review" ? "Awaiting handoff" : "No tasks"}</div>}
            </section>
          );
        })}
      </div>
      <div className="pc-panel pc-selected">
        <ListChecks size={22} />
        <b>
          {task.id.toUpperCase()} · {task.title}
        </b>
        <span>After {task.after.join(" + ").toUpperCase() || "intake"}</span>
        <p>{task.stage < run.stage ? task.report : task.detail.split("\n")[0].split("] ").at(-1)}</p>
      </div>
    </>
  );
}

export function ReviewPanel(lab: Lab) {
  const { id, run, dispatch } = lab,
    c = crews[id],
    ready = run.stage === gate;
  const [error, setError] = useState(false);
  const shop = id === "shop";
  return (
    <div className="pc-split">
      <section className="pc-panel pc-review">
        <div className="pc-bar">
          <h3>
            {shop ? <GitPullRequest size={19} /> : <FileText size={19} />}
            {shop ? "Pull request preview" : "Explanation"}
          </h3>
          <span className="pc-meta">{shop ? "Local draft · unpublished" : "Read only"}</span>
        </div>
        <article>
          <h2>{shop ? "Hold the payment image update" : "Voting image assessment"}</h2>
          <Agent {...lab} role="Principal" detail />
          <p>{c.decision}</p>
          <h4>Review evidence</h4>
          <p>
            <b>{c.source}</b> · {c.trace}
          </p>
          <p>
            <b>{c.scan}</b> · {c.unknown}
          </p>
          <div className="pc-note">
            <b>
              <LockKeyhole size={15} /> {c.policy}
            </b>
            <p>
              {shop
                ? "Review the proposed text only. No branch, pull request or deployment will be created."
                : "No remediation, code change or pull request is allowed for this ticket."}
            </p>
          </div>
        </article>
      </section>
      <section className="pc-panel pc-detail">
        <div className="pc-bar">
          <h3>
            <UserRound size={17} /> Human review
          </h3>
        </div>
        <div className="pc-review-body">
          {!ready ? (
            <>
              <p>Waiting for the Distinguished Engineer to hand off S7.</p>
              <button className="pc-link" onClick={() => lab.go("execution")}>
                See execution <ArrowRight size={15} />
              </button>
            </>
          ) : (
            <>
              <h4>{run.review ? "Assigned reviewer" : "Choose a reviewer"}</h4>
              {run.review && (
                <div className="pc-aside">
                  <UserRound size={21} />
                  <b>@{run.review.reviewer}</b>
                </div>
              )}
              <p>Local rehearsal only. Nobody will receive a notification.</p>
              {!run.review?.decision && (
                <RequestReviewer
                  forge="GitHub"
                  steer={true}
                  busy={false}
                  loading={false}
                  request={async (name) => {
                    const e = { type: "assign", name } as const;
                    if (advance(run, e) === run) {
                      setError(true);
                      return false;
                    }
                    dispatch(e);
                    setError(false);
                    return true;
                  }}
                />
              )}
              {error && <p role="alert">Use a human handle outside the crew roster.</p>}
              {run.review &&
                (!run.review.decision ? (
                  <>
                    <hr />
                    <h4>Simulate reviewer response</h4>
                    <button className="pc-cta" onClick={() => dispatch({ type: "acknowledged" })}>
                      <Check size={16} /> Acknowledge
                    </button>
                    <button className="pc-btn" onClick={() => dispatch({ type: "changes" })}>
                      Request changes
                    </button>
                  </>
                ) : (
                  <div className="pc-aside">
                    {run.review.decision === "changes" ? (
                      <>
                        <TriangleAlert size={16} />
                        Changes requested · held
                      </>
                    ) : (
                      <>
                        <Check size={16} />
                        Acknowledged locally
                      </>
                    )}
                  </div>
                ))}
            </>
          )}
        </div>
      </section>
    </div>
  );
}
