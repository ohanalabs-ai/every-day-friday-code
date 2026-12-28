import { useState, useEffect, type ComponentType } from "react";
import { FridayActivity } from "./Activity.js";
import {
  Radio,
  Activity,
  ArrowLeft,
  ChevronRight,
  PanelsTopLeft,
  GitPullRequest,
  ListTree,
  Brain,
  ShieldCheck,
  Kanban,
  Code2,
  Play,
  RotateCcw,
  Pause,
  StepForward,
  Boxes,
  PanelLeft,
  SlidersHorizontal,
  type LucideIcon,
} from "lucide-react";
import { advance, crews, gate, plan, type Run, type Crew, type Event } from "../../cockpit/crew.js";
import { Execution, Board, Tree, ReviewPanel } from "./Work.js";
import { Memory, Security } from "./Evidence.js";
import { type Lab } from "./common.js";
import "./cockpit.css";

type Module = { id: string; title: string; icon: LucideIcon; view: ComponentType<Lab>; optional?: boolean };
// Static, reviewed components only. No script URLs or module names from the browser.
const modules: Module[] = [
  { id: "execution", title: "Execution", icon: Activity, view: Execution },
  { id: "friday", title: "Friday activity", icon: Radio, view: FridayActivity },
  { id: "tree", title: "Delegation", icon: ListTree, view: Tree },
  { id: "tasks", title: "Task board", icon: Kanban, view: Board },
  { id: "review", title: "Human review", icon: GitPullRequest, view: ReviewPanel },
  { id: "security", title: "CVE findings", icon: ShieldCheck, view: Security, optional: true },
  { id: "memory", title: "Memory", icon: Brain, view: Memory, optional: true },
];
const initial = (): Run => ({ stage: 2 });
export default function Cockpit() {
  const [id, crew] = useState<Crew>("vote"),
    [view, open] = useState("execution"),
    [running, play] = useState(false),
    [enterprise, route] = useState(true),
    [config, configure] = useState(false);
  const [runs, update] = useState<Record<Crew, Run>>({ vote: initial(), shop: initial() });
  const [hidden, hide] = useState<string[]>([]);
  const [collapsed, toggle] = useState(() => window.innerWidth <= 1050);
  const run = runs[id],
    c = crews[id],
    tasks = plan(id);
  const selected = modules.find((m) => m.id === view) ?? modules[0],
    Panel = selected.view;
  function go(key: string) {
    if (key === "friday") play(false);
    if (hidden.includes(key)) hide(hidden.filter((k) => k !== key));
    open(key);
    configure(false);
  }
  function dispatch(e: Event) {
    update((r) => ({ ...r, [id]: advance(r[id], e) }));
  }
  useEffect(() => {
    if (!running) return;
    if (run.stage >= gate) {
      play(false);
      return;
    }
    const t = setTimeout(() => dispatch({ type: "next" }), 2400);
    return () => clearTimeout(t);
  }, [id, running, run.stage]);
  const ready = run.stage === gate;
  const actual = view === "friday" && !config;
  return (
    <div className={"pc-root" + (collapsed ? " pc-folded" : "")}>
      <aside>
        <div className="pc-org">
          <span>
            <Boxes size={22} />
          </span>
          <div>
            planeo.dev<small>Friday Code</small>
          </div>
        </div>
        <div className="pc-label">Crews</div>
        {(["vote", "shop"] as Crew[]).map((key) => (
          <button
            key={key}
            className="pc-menu pc-crew"
            aria-pressed={id === key}
            onClick={() => {
              play(false);
              crew(key);
              configure(false);
            }}
          >
            <span aria-hidden>{key === "vote" ? "W" : "P"}</span>
            {crews[key].name}
            {key === id && <ChevronRight size={16} />}
          </button>
        ))}
        <div className="pc-label">Workspace</div>
        {modules
          .filter((m) => !hidden.includes(m.id))
          .map(({ id: key, title, icon: Icon }) => (
            <button key={key} className="pc-menu" aria-pressed={!config && view === key} onClick={() => go(key)}>
              <Icon size={17} />
              {title}
              {key === "tasks" && (
                <span aria-hidden className="pc-total">
                  {tasks.length}
                </span>
              )}
              {key === "review" && ready && !run.review?.decision && <i />}
            </button>
          ))}
        <div className="pc-bottom">
          <button
            className="pc-menu"
            aria-pressed={config}
            onClick={() => {
              play(false);
              configure(!config);
            }}
          >
            <SlidersHorizontal size={16} />
            Customize views
          </button>
          <a className="pc-menu" href="/">
            <ArrowLeft size={16} />
            Back to Friday
          </a>
        </div>
      </aside>
      <main>
        <header>
          <button className="pc-link" aria-label="Toggle sidebar" onClick={() => toggle(!collapsed)}>
            <PanelLeft size={18} />
          </button>
          <span>{c.name}</span>
          <ChevronRight size={13} />
          <b>{config ? "Customize views" : selected.title}</b>
          <div className="pc-spacer" />
          {actual ? (
            <span className="pc-meta">Read only · Friday API</span>
          ) : (
            <>
              <span className="pc-sample">Demo · simulated agents</span>
              <button className="pc-switch" role="switch" aria-checked={enterprise} onClick={() => route(!enterprise)}>
                Cloud overlays <span />
              </button>
            </>
          )}
        </header>
        <div className="pc-scroll" key={view + id + config}>
          <div className="pc-content">
            {actual ? (
              <div className="pc-heading">
                <h1>{c.name}</h1>
              </div>
            ) : (
              <>
                <div className="pc-heading">
                  <div>
                    <div className="pc-inline">
                      <span className="pc-ticket">{c.ticket}</span>
                      <span className="pc-meta">{c.policy}</span>
                    </div>
                    <h1>{c.goal}</h1>
                    <span className="pc-inline pc-repo">
                      <Code2 size={15} />
                      planeodev/{c.repo}
                    </span>
                  </div>
                  <div className="pc-controls">
                    <button
                      className="pc-btn"
                      aria-label="Restart replay"
                      onClick={() => {
                        play(false);
                        dispatch({ type: "restart" });
                      }}
                    >
                      <RotateCcw size={15} />
                    </button>
                    <button
                      className="pc-btn"
                      disabled={ready}
                      onClick={() => {
                        play(false);
                        dispatch({ type: "next" });
                      }}
                    >
                      <StepForward size={15} />
                      Step
                    </button>
                    <button className="pc-cta" disabled={ready} onClick={() => play(!running)}>
                      {ready ? <GitPullRequest size={16} /> : running ? <Pause size={15} /> : <Play size={15} />}
                      {ready ? "Handed off" : running ? "Pause" : "Play replay"}
                    </button>
                  </div>
                </div>
                <div className="pc-progress">
                  {["Intake", "Plan", "Investigate", "Trace", "Synthesize", "Handoff", "Review"].map((label, i) => (
                    <span key={label} className={i === run.stage ? "pc-now" : i < run.stage ? "pc-past" : ""}>
                      {label}
                    </span>
                  ))}
                </div>
              </>
            )}
            {config ? (
              <section className="pc-panel">
                <div className="pc-bar">
                  <h3>
                    <PanelsTopLeft size={18} /> Desktop views
                  </h3>
                  <span className="pc-meta">Built into Friday</span>
                </div>
                {modules.map(({ id: key, title, optional, icon: Icon }) => (
                  <div className="pc-between pc-module" key={key}>
                    <span className="pc-inline">
                      <Icon size={18} />
                      {title}
                    </span>
                    {optional ? (
                      <button
                        className="pc-switch"
                        role="switch"
                        aria-label={title}
                        aria-checked={!hidden.includes(key)}
                        onClick={() => {
                          if (view === key) open("execution");
                          hide(hidden.includes(key) ? hidden.filter((x) => x !== key) : [...hidden, key]);
                        }}
                      >
                        {hidden.includes(key) ? "Off" : "On"} <span />
                      </button>
                    ) : (
                      <span className="pc-meta">Core</span>
                    )}
                  </div>
                ))}
              </section>
            ) : (
              <Panel id={id} tasks={tasks} run={run} enterprise={enterprise} dispatch={dispatch} go={go} />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
