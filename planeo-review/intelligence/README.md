# Archify is part of the work record

Require a diagram for the relevant decision, accessible from each cockpit layout. The diagram, evidence references and explanation should travel together when a Principal hands work to a human or the Distinguished Engineer briefs the CTO. Start with the [interactive viewer](http://127.0.0.1:43971/#architecture) or open a local HTML file below.

| Question | Interactive file | Evidence and limits |
| --- | --- | --- |
| What owns which state? | [Desktop architecture](views/desk.html) | The Alma patch and native test log support the map. It describes the intended code paths. |
| What did this PR change? | [Alma PR 1](views/pr.html) | The native slice of [the pilot](https://github.com/ohanalabs-ai/alma/pull/1) touches seven files. The map omits the experiment bundle. |
| What else must we check? | [Change impact](views/impact.html) | The fixture import analysis and recorded Graphify graph agree on three incoming dependencies. Dynamic dispatch and other languages need separate checks. |
| How can we reproduce the failure? | [Compozy symptom](views/bug.html) | Opening another profile’s terminal failed. The owning profile worked. An observed sequence can document recovery while the cause is open. |
| Why was the release held? | [Vote handoff](views/handoff.html) | The synthetic eight-event record shows which specialist reviews led to the human decision. Two checkpoints are omitted in the picture. The workload being ready does not establish release identity. |

![Alma pull request diagram in the decision lab](../walkthrough/08-diagram-1.png)

## Integration decision

The [linked Herdr plugin at 8557db3](https://github.com/bozoinc/archify-herdr-plugin/blob/8557db3ecf37ad2f1aff4447e3f2aeffd29624e6/entry.js) exports a CommonJS `init(pane)` callback that opens a fixed, bundled HTML page using `open` or `xdg-open`. Its [declared command](https://github.com/bozoinc/archify-herdr-plugin/blob/8557db3ecf37ad2f1aff4447e3f2aeffd29624e6/herdr-plugin.toml) runs `node entry.js`. In an isolated CommonJS folder that command returned zero without calling the callback or generating a diagram. This plugin was absent from our frozen Herdr indexes. We have no evidence of it generating a current repo map in Herdr App.

The local workflow therefore uses the [Archify 3.5.0 renderer](https://github.com/tt-a1i/archify/tree/4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87) directly. It takes curated structured inputs, validates them and produces portable interactive HTML. The Planeo Herdr pane opens the local viewer. The viewer presents five diagrams in a sandboxed frame with a source panel. No GitHub posting, repository upload, paid model or external rendering service is needed. [Checks](../evidence/verified/archify.txt) covered nine artifact checks per file and zero composition warnings or errors. [Index](index.json) includes SHA-256 for the underlying evidence, inputs and output. Hashes identify reviewed bytes. They do not establish truth or sign the diagram.

## Reproduce from the decision lab root

Use Git, Python 3.11+ and Node 22. Review the upstream CLI and its dependencies before executing code. Use a new temporary directory and a checkout with no credentials or network permissions during rendering.

```bash
work="$(mktemp -d)"
git clone https://github.com/tt-a1i/archify.git "$work/archify"
git -C "$work/archify" checkout --detach 4bf3d33a43a7f95e8c0af6c6194eafda4fcc8c87
python3 tools/architecture.py "$work/archify"
python3 tools/verify_review.py
```

The builder checks the renderer revision, file set, graph agreement, observed error and event count. It is deliberately tied to these fixtures. A new PR needs reviewed inputs and an updated map. Preserve [renderer notices](notices/). Use `python3 tools/standalone.py ../Planeo-Decision.html` to embed new charts after review.

## Planeo acceptance criteria

1. The Principal requests a diagram type for the current organization, crew, workspace, ticket and exact base and head revisions. The service rechecks access to each source. Never execute checked-out project code to draw a map.
2. Collect the approved diff summary, graph edges, test outcomes, observations and receipt references. Distinguish observed facts from proposed relationships and unknowns. Redact secrets and restricted paths before rendering. Use the same scope for the accessible text explanation.
3. Validate structured inputs, render offline in a restricted worker, store content hashes and bind a signed receipt to the source set, renderer revision and outputs. Refuse stale diagrams when the reviewed revision changes. Show the hold or next action with links back to the proof.
4. Publish the authorized artifact to the PR review, task, Rekorda observation and briefing only after the relevant human and repository policy allow it. In voice or video, explain the decision and direct reviewers to the same scoped link. Measure whether the recipient can identify the change, risk, owner and next step unaided.

These four steps specify the production integration. This package implements the local evidence builder, renderer and viewer.
