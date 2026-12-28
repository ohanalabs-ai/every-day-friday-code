# Planeo cockpit screenshots

[Launch instructions and test plan](README.md) · [Earlier screenshots on PR #1](https://github.com/ohanalabs-ai/every-day-friday-code/pull/1)

These are Chromium captures of Friday's local UI. The replay uses simulated agent results. The terminal, Friday activity and A2A captures use a temporary checkout combining this branch with the original pilot at `54ba4e5`. Icons reflect route selection. No paid model call, live cloud sign-in or real review is represented.

## Claude Code and Codex with AWS, Google and Azure

A simulated workflow shows parallel specialists, the selected harness and its illustrative provider.

![Claude Code and Codex with AWS, Google and Azure](screens/execution.png)

## Delegation tree

The crew lead delegates to the workspace Principal. The three specialists report back before handoff.

![Delegation tree](screens/delegation.png)

## Kanban task board

Friday's planner makes source verification wait for the workload and image tasks. The separate human checkpoint waits for S7.

![Kanban task board](screens/board.png)

## Human review of an agent proposal

Friday’s shared reviewer input assigned a sample reviewer locally. The proposal remains unpublished. No notification was sent.

![Human review of an agent proposal](screens/human-review.png)

## AWS overlay on Claude Code

A real shell in VotePrincipal’s own folder with the pilot’s Bedrock preview route.

![AWS overlay on Claude Code](screens/terminal-aws.png)

## Google overlay on Claude Code

The Vertex preview in the original pilot terminal and crew sidebar.

![Google overlay on Claude Code](screens/terminal-google.png)

## Azure overlay on Codex

The VoteDocker shell reports its own directory. The Codex mark carries the Azure overlay.

![Azure overlay on Codex](screens/terminal-azure.png)

## Friday API with the AWS and Azure preview

The connected pilot returns five native teammates in the selected folder. The dry run correctly reports no live turns.

![Friday API with the AWS and Azure preview](screens/activity-aws.png)

## Friday API with the Google preview

The same read-only view using the Google pilot configuration.

![Friday API with the Google preview](screens/activity-google.png)

## A2A execution and human input

The local A2A fixture returned completed, input required, follow-up and working states. The test then canceled the task.

![A2A execution and human input](screens/a2a-execution.png)

## Unverified exposure

The sample finding lacks the evidence required to tie a CVE to a deployed image.

![Unverified exposure](screens/missing-evidence.png)

## CVE report viewer

The Trivy importer shows training data with public CVE IDs. These are not findings against Friday or Planeo.

![CVE report viewer](screens/cves.png)

## Rekorda-style observations

A sample trace, a gap and an inference are labeled separately.

![Rekorda-style observations](screens/observations.png)

## OKF draft

An unapproved sample Markdown export with source references.

![OKF draft](screens/okf.png)

## Vote data flow in local Neo4j

A real read against a disposable database with five seeded components. Click any node to inspect its relationships.

![Vote data flow in local Neo4j](screens/neo4j.png)

## Boutique review in local Neo4j

A separate scope holds the proposal review path. This is a sample review flow, with no claim of app repository access.

![Boutique review in local Neo4j](screens/boutique-graph.png)

## Customizing desktop panels

Toggle the two optional built-in panels. Runtime third-party code loading is outside this experiment.

![Customizing desktop panels](screens/extensions.png)
