import { useEffect, useState } from "react";
import {
  ShieldCheck,
  FileText,
  Layers,
  GitFork,
  RefreshCw,
  BookOpen,
  ArrowRight,
  CircleHelp,
  Box,
  Database,
  Server,
  Code2,
  Network,
  FileUp,
} from "lucide-react";
import { crews, facts, type Crew } from "../../cockpit/crew.js";
import type { Graph } from "../../cockpit/graph.js";
import { parseTrivy, type Finding } from "../../cockpit/trivy.js";
import { Agent, type Lab } from "./common.js";

export function Security(lab: Lab) {
  const c = crews[lab.id];
  const [sample, markSample] = useState(false);
  const [rows, load] = useState<Finding[] | null>(null),
    [error, fail] = useState("");
  const [filter, choose] = useState("All");
  const filtered = rows?.filter((r) => filter === "All" || r.severity === filter);
  return (
    <>
      <div className="pc-between pc-tools">
        <span className="pc-inline">
          <ShieldCheck size={18} />
          {rows ? (sample ? "Training report · synthetic CVE examples" : "Local Trivy report") : "Sample image evidence"} · {c.env}
        </span>
        {rows ? (
          <button className="pc-btn" onClick={() => load(null)}>
            Clear report
          </button>
        ) : (
          <label className="pc-btn">
            <FileUp size={16} /> Import Trivy JSON
            <input
              type="file"
              accept=".json,application/json"
              aria-label="Import Trivy JSON"
              onChange={async (e) => {
                const file = e.currentTarget.files?.[0];
                e.currentTarget.value = "";
                if (!file) return;
                fail("");
                try {
                  if (file.size > 5_000_000) throw Error("Select a report under 5 MB.");
                  const text = await file.text();
                  const report = JSON.parse(text);
                  markSample(report?.ArtifactName === "Training data only. No installed software was scanned.");
                  load(parseTrivy(report));
                  choose("All");
                } catch (err) {
                  fail(err instanceof SyntaxError ? "Invalid JSON." : (err as Error).message);
                }
              }}
            />
          </label>
        )}
      </div>
      {error && <p role="alert">{error}</p>}
      {rows ? (
        <section className="pc-panel">
          <div className="pc-bar">
            <h3>{filtered?.length} CVE records</h3>
            <select aria-label="Severity" value={filter} onChange={(e) => choose(e.target.value)}>
              {["All", "CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"].map((x) => (
                <option key={x}>{x}</option>
              ))}
            </select>
          </div>
          <table>
            <thead>
              <tr>
                {["CVE", "Severity", "Package", "Installed"].map((x) => (
                  <th key={x}>{x}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filtered?.map((r, i) => (
                <tr key={i}>
                  <td className="pc-mono">{r.id}</td>
                  <td>
                    <span className="pc-risk" data-severity={r.severity}>
                      {r.severity}
                    </span>
                  </td>
                  <td>{r.pkg}</td>
                  <td>{r.version}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ) : (
        <div className="pc-split">
          <section className="pc-panel">
            <div className="pc-bar">
              <h3>
                <Box size={17} />
                {c.workload}:demo
              </h3>
              <span className="pc-risk">Unverified</span>
            </div>
            <article>
              <h2>Is a vulnerability confirmed?</h2>
              <p>{c.decision}</p>
              <div className="pc-note">
                <b>{c.scan} · Missing evidence</b>
                <p>{c.unknown}</p>
              </div>
              <p>The example has no verified CVE identifier. Import an existing Trivy report to inspect its findings.</p>
              <button className="pc-link" onClick={() => lab.go("memory")}>
                Inspect the evidence <ArrowRight size={15} />
              </button>
            </article>
          </section>
          <section className="pc-panel pc-detail">
            <div className="pc-bar">
              <h3>Assessment owner</h3>
            </div>
            <Agent {...lab} role="Docker" detail />
            {["Image digest", "Build provenance", "Scan timestamp", "Exposure"].map((x) => (
              <div className="pc-unknown" key={x}>
                <span>{x}</span>
                <span>
                  <CircleHelp size={14} /> Unknown
                </span>
              </div>
            ))}
          </section>
        </div>
      )}
      <p className="pc-foot">Files stay in this view and clear when you leave. A report alone cannot establish which image is deployed.</p>
    </>
  );
}
function GraphPanel({ id }: { id: Crew }) {
  const c = crews[id];
  const [data, set] = useState<Graph>(),
    [error, fail] = useState(false),
    [rev, reload] = useState(0),
    [index, select] = useState(1);
  useEffect(() => {
    const controller = new AbortController();
    set(undefined);
    fail(false);
    fetch("/api/planeo/evidence/" + id, { signal: controller.signal, cache: "no-store", redirect: "error" })
      .then(async (r) => {
        if (!r.ok) throw Error();
        const g = await r.json();
        if (!controller.signal.aborted) set(g);
      })
      .catch(() => {
        if (!controller.signal.aborted) fail(true);
      });
    return () => controller.abort();
  }, [id, rev]);
  const rows = data?.rows ?? [],
    nodes = rows.length ? [rows[0].from, ...rows.map((x) => x.to)] : [];
  const icons = [Code2, Database, Server, Database, Network];
  return (
    <section className="pc-panel">
      <div className="pc-bar">
        <h3>
          <GitFork size={17} /> {c.question}
        </h3>
        <div className="pc-inline">
          <span className="pc-meta">
            {error ? "Unavailable" : !data ? "Reading…" : data.source === "neo4j" ? "Local Neo4j · connected" : "Fixture · offline"}
          </span>
          <button className="pc-link" aria-label="Reload graph" onClick={() => reload(rev + 1)}>
            <RefreshCw size={16} />
          </button>
        </div>
      </div>
      {error ? (
        <article role="alert">The local graph is unavailable or incomplete. Restore Neo4j and reload.</article>
      ) : (
        data && (
          <>
            <div className="pc-graph pc-dots">
              {nodes.map((node, i) => {
                const Icon = icons[i];
                return (
                  <div className="pc-vertex" key={node}>
                    <button aria-pressed={index === i} onClick={() => select(i)}>
                      <Icon size={27} />
                      <b>{node}</b>
                      <small>{c.kinds[i]}</small>
                    </button>
                    {rows[i] && (
                      <div className="pc-edge">
                        {rows[i].relation}
                        <span />
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
            <div className="pc-source">
              <div>
                <h4>{nodes[index]}</h4>
                <p>
                  {c.kinds[index]} · {c.name}
                </p>
              </div>
              <div>
                <h4>Relationships</h4>
                {rows
                  .filter((r) => [r.from, r.to].includes(nodes[index]))
                  .map((r) => (
                    <p key={r.relation}>
                      {r.from} → {r.to} · {r.relation}
                    </p>
                  ))}
              </div>
              <div>
                <h4>Source</h4>
                <p>
                  {rows[index]?.source ?? rows.at(-1)?.source} · {c.ticket}
                </p>
                <small>Synthetic evidence · no commit verified</small>
              </div>
            </div>
          </>
        )
      )}
    </section>
  );
}
export function Memory(lab: Lab) {
  const c = crews[lab.id],
    [tab, select] = useState("Observations");
  const source =
    "---\ntitle: " +
    c.goal +
    "\ntype: decision\nstatus: draft\ntags: [planeo.dev, " +
    c.name +
    ", " +
    c.ticket +
    "]\n---\n\n# " +
    c.goal +
    "\n\n" +
    c.decision +
    "\n\n## Evidence\n\n- [" +
    c.source +
    "] " +
    c.trace +
    "\n- [" +
    c.scan +
    "] " +
    c.unknown +
    "\n";
  return (
    <>
      <div className="pc-between pc-tools">
        <div className="pc-tabs">
          {["Observations", "OKF", "Neo4j graph"].map((x, i) => {
            const Icon = [Layers, BookOpen, GitFork][i];
            return (
              <button key={x} aria-pressed={tab === x} onClick={() => select(x)}>
                <Icon size={16} />
                {x}
              </button>
            );
          })}
        </div>
        <span className="pc-mono">planeo.dev / {c.name}</span>
      </div>
      {tab === "Neo4j graph" ? (
        <GraphPanel id={lab.id} />
      ) : tab === "OKF" ? (
        <section className="pc-panel">
          <div className="pc-bar">
            <h3>
              <FileText size={17} />
              {c.ticket.toLowerCase()}.md
            </h3>
            <a download={c.ticket + ".md"} className="pc-link" href={"data:text/markdown;charset=utf-8," + encodeURIComponent(source)}>
              Download draft
            </a>
          </div>
          <pre>{source}</pre>
        </section>
      ) : (
        <div className="pc-panel">
          <div className="pc-bar">
            <h3>Observation log</h3>
            <span className="pc-meta">Synthetic · untrusted</span>
          </div>
          {facts(lab.id).map((f) => (
            <div key={f.ref} className="pc-fact">
              <Agent {...lab} role={f.agent} />
              <div>
                <b>{f.kind}</b>
                <p>{f.text}</p>
              </div>
              <span className="pc-mono">{f.ref}</span>
            </div>
          ))}
        </div>
      )}
      <p className="pc-foot">
        Rekorda preview · The traces and draft are examples. No retention or promotion to an approved knowledge bank.
      </p>
    </>
  );
}
