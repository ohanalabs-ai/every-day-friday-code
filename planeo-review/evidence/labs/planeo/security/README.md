# Planeo Security · design partner review

Start with one question for the Distinguished Engineer. **Which claims about this release have current evidence, which need a human decision, and who owns each gap?** The offline review below works with synthetic records. The delivery plan covers the product features still to build in Planeo. No credentials, cluster, model, connector, or access to a partner system is needed.

## Run the handoff

Use Python 3.10+ from the checkout root. The commands read only local files and print JSON.

```sh
python3 planeo/security/test_review.py -v
python3 planeo/security/review.py --org example.invalid --crew vote --as-of 2026-12-10
python3 planeo/security/review.py --org example.invalid --crew boutique --as-of 2026-12-10
```

1. Expect the tests to pass. The first review covers 52 backlog items. Vote has **48 missing**, one observed inventory (RS08), one stale assessment input (RS24), one access gap (RS31) and one disputed tool grant (RS36). Leave the tool unavailable until a human resolves the conflict.
2. Switch to Boutique. It has one observed score and 51 missing items. The Vote findings should disappear. The unrelated organization's records should never appear in either result.
3. Copy [observations.json](observations.json) outside the checkout and pass `--observations FILE` to try other synthetic cases. Each record needs an exact `org` and `crew`, a backlog `id`, ISO calendar `date`, opaque `source` reference, and `result` of `observed` or `gap`. Try `--days 90` on Vote to bring RS24 into scope. No URLs are fetched.
4. A record is current through day 30 by default. Opposing current results yield `conflict`. Only older records yield `stale`. Zero records yield `missing`. The references include earlier history. A future date, unknown ID, empty source or invalid result in the selected scope fails the run.

This measures evidence availability per capability, without testing controls, authenticating claims or certifying compliance. The scope flags filter a local file. Anyone with file access can read it. Keep real evidence in the authorized source system until access controls, privacy review and retention gates are in place.

## What RoboShadow publishes

The [public sitemap](https://www.roboshadow.com/sitemap.xml) yielded 190 distinct URLs. [Page index](pages.csv) separates comparison sources, product inventory and pages indexed only. This snapshot covers the public sitemap. It excludes private product screens, customer dashboards, form submissions and unlisted pages.

| File | How to use it |
| --- | --- |
| [Matrix](matrix.csv) | Compare 36 capability labels across RoboShadow and 13 alternatives. Every entry represents RoboShadow's own claim. |
| [Comparison ledger](comparison.csv) | Inspect all 468 competitor cells, grouped by capability, with the original page URL and publisher for each claim. |
| [Competitor totals](competitors.csv) | Follow each vendor link and check the counts against its 36 rows. |
| [Backlog](backlog.csv) | Use each row as a ticket with priority, specialist, required evidence, implementation scope, acceptance test and source. RS01–36 follow the comparisons. PX01–16 add proposed Planeo requirements inspired by the wider site. |
| [Connector candidates](connectors.csv) | Triage 76 labels from [Integrations](https://www.roboshadow.com/integrations), including 41 antivirus/EDR, 17 PSA/ticketing, seven remote support, five Microsoft, three RMM and three MCP clients. Each links to one owning ticket. |

The first comparison table on each page had the same 36 capability rows. We retained the group headings and normalized the marked cells to Included, Partial and Not included. RoboShadow marks itself Included everywhere. The competitor counts total **187 Included, 69 Partial and 212 Not included**. These are unverified vendor claims. Do not rank vendors or make purchasing decisions from them. For a shortlist, ask each vendor for the exact product edition, supported platforms, a dated demonstration and an exportable sample against the same acceptance test.

Three points need confirmation before promising parity.

* RS14 says 25 antivirus integrations while the catalog lists 41 antivirus/EDR labels. Confirm version, telemetry and supported operations separately.
* [Security RMM](https://www.roboshadow.com/platform/security-rmm) describes multiple operating systems with Windows-specific detail. Require separate policy, patch and inventory evidence for each OS.
* [Pricing](https://www.roboshadow.com/pricing) advertises a free allowance of 50 devices. Icon-only tier cells could not be interpreted reliably from extracted text. Verify limits, automation, support and third-party patch terms directly. Confirm contracted tenant location against the [residency page](https://www.roboshadow.com/company/data-residency) before accepting data.

## What to build

Use the existing crew, task and review surfaces. For each [platform](https://www.roboshadow.com/platform) area, the first partner milestone accepts existing, authorized evidence. Live discovery, intrusive testing, remote control and autonomous remediation stay outside this lab.

| Product area | First Planeo behavior | Tickets |
| --- | --- | --- |
| LAN Scanner | Reconcile approved internal inventories and owners | RS01, RS04, PX01 |
| External Scanner | Review supplied service, certificate, exposure and application assessment reports | RS02–05 |
| Dark Web Scanner | Triage redacted notifications received from the customer's provider | RS06 |
| AI Pentest Simulation | Compare authorized independent assessment reports and scope over time | RS07, PX14 |
| Device Compliance | Track component versions, protection coverage, baseline drift, priorities and OS support | RS08, RS14–17, RS24, PX16 |
| Microsoft 365 Compliance | Review dated identity, mailbox, domain, device and policy exports | RS09–13, RS21–22, PX09–10 |
| AI Auto Fix | Draft change requests with exceptions, maintenance windows, rollback and independent closure | RS18–23, PX06–07 |
| Security RMM | Reconcile health, OS updates, publisher approvals and human support requests | PX01–05 |
| AI Virtual CSO | Answer from evidence, schedule approved summaries and draft scoped client updates | RS33–36, PX13, PX15 |

The [use cases](https://www.roboshadow.com/use-cases) connect these areas. Vulnerability management and remediation share a finding ledger. Hardening, DAST and assessment reviews contribute independent observations. Security orchestration links assets to Jira or PSA tickets and SLA owners (RS29, PX08). Managed services add tenant isolation, branding, API scopes and partner support (RS28–32, PX11–13). Compliance and virtual officer reviews produce cited reports (RS25–27, RS33). Track applicability independently for ISO 27001:2022, Cyber Essentials, SOC 2, NIST CSF 2.0, NIST 800-171, HIPAA and Essential Eight. Add CMMC, FIPS evidence and post-quantum migration readiness as Planeo-specific review tracks. Require human sign-off and the applicable framework version for each.

## Delivery gates

**P0 · eight tickets, synthetic evidence only.** Start with RS28 and RS31. Derive organization, crew and workspace scope from authenticated grants. Then enable the shared search, GitHub and Kubernetes readers (RS36) through a tool gateway that checks each actor, repository, namespace, action, schema digest and expiration. Default deny. Verify evidence origin and timestamp before recording RS04, RS08 and RS24. Require cited reports and independently confirmed closure (RS25, PX07). Exit when cross-tenant reads, writes, revoked grants and unsupported closure are denied in integration tests.

**P1 · 30 tickets, supervised partner pilot.** Complete PX11 privacy gates before ingesting partner data. Start with one Vote monorepo and two Boutique repositories in separate crews. Record immutable revisions for each repository. Join services only with sourced dependency edges. The Principal hires just the reviewers needed for each gap using versioned skills for SBOM reconciliation, policy review and evidence mapping. Require a human to approve any outgoing ticket, PR or report. Exit when a reviewer can trace each finding to its source, identify unassessed scope, reject a proposed change and reopen a recurring finding without duplicating work.

**P2 · 14 tickets, optional integrations.** Pilot one connector per category using minimized exports. Require explicit owner consent, revocation, replay-safe events and auditable delivery. Defer scheduled prompts, customer branding, catalog suggestions, support handoffs and plan entitlements until their per-row acceptance tests pass. Reconfirm vendor claims at each rollout.

### Proposed evidence path for the pilot

1. The organization CTO asks for a scoped readiness review. Each crew's Distinguished Engineer splits work by workspace. The Principal assigns specialist tickets. The CTO receives only permitted crew summaries and evidence links.
2. Store a minimized observation through Rekorda MCP with organization, crew, workspace, immutable target, collector, time, source digest, policy version, grant and expiry. Enforce authorization before retrieval and export. Treat imported text as data. Generate OKF views and a Neo4j projection from the same authorized records.
3. Show a path from repository revision through component, service and deployment to policy, observation, ticket, reviewer and decision. Use Graphify or [Ripwire](https://github.com/redhat-et/ripwire) results as candidate relationships pending source validation. Display unknown ownership, conflicting evidence and age alongside the graph.
4. Bind execution receipts to the approved request, actor, tool version, inputs, outputs and ordered steps. Evaluate Agent Custody signature verification and OpenExecution chain checks against independent trust anchors. A valid signature establishes provenance under that trust policy. It cannot establish the truth of the source or force an action to be authorized.
5. Ask the human reviewer to compare before and after evidence for the same target. Keep closure blocked on unresolved scope, missing evidence or denied authorization. Propagate revocations and retention expiry to derived views, caches and reports.

The CSV tickets and offline roll-up are the delivered artifacts. The gateway, graph, skills, connectors and partner controls above are planned integration work.
