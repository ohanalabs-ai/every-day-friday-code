# Herdr enterprise evaluation queue

**Try Board and Cockpit for the operator workflow, Skillshare for inventory, Sheepdog for voice and Mission for triage.** Retain Alma as the native host. A Herdr App mod expects the Herdr App runtime. A working hc terminal does not give Alma its mod system. Test these candidates in a separate disposable Herdr App installation. Lift interaction patterns into the native desk or connect through a documented, scoped interface. A direct load into Alma has not been demonstrated.

[Public gallery](https://herdr.dev/gallery/) · [Mods](https://herdr.dev/gallery/?type=mods) · [Full ranking](catalog/ranking.csv) · [Recipe hashes](catalog/reviewed.json)

[Customer interview and ten additional candidates](studio/README.md) · [Tested switcher](herdr/README.md) · [Full layouts CSV](catalog/all-layouts.csv) · [Full mods CSV](catalog/all-mods.csv) · [Architecture output](intelligence/README.md)

## What was searched

The [gallery client](https://herdr.dev/live/gallery.js) uses two indexes. The [mods snapshot](https://assets.herdr.dev/mods/index.json) at 2026-12-28 04:30 UTC includes 1,941 listings. The [layout snapshot](https://assets.herdr.dev/layouts/index.json) at 2026-12-27 18:00 UTC includes 966. The downloaded versions are [mods.json](catalog/mods.json) and [layouts.json](catalog/layouts.json). These are separate generation times. The gallery publisher reports no truncation and skipped 252 mod and 58 layout source records. The coverage claim is all 2,907 published entries in these snapshots. It excludes skipped repositories, unlisted work, community posts and subsequent changes.

The screening uses title and blurb for all entries. Thirty-five initial recipes and [ten additional layouts](studio/layouts.js) were fetched at the recorded revisions. The 45 recipe digests are retained in the full CSV. Twenty original integration notes and the additional ten layout evaluations reflect targeted reading. Of those ten we launched Officetime, Orrery and Darkroom in a separate disposable Herdr App session. The decision app loads no remote images or gallery code automatically. Links to 2,730 online previews, including 915 layout previews, open only by request. Author thumbnails, native captures and source-only evaluations are identified separately.

## Score out of 100

| Points | Reason |
| --- | --- |
| 0–30 | 10 per matched capability, capped at three. Nine keyword groups are visible in [index.py](tools/index.py). |
| 0 or 10 | A security or control-related keyword. This can also mean the feature requires extra scrutiny. |
| 0–10 | Push age relative to that index. Through 30 days earns 10, 90 earns 6, 180 earns 2, otherwise 0. Repository activity can differ from mod maintenance. |
| 0–8 | Floor of twice log base 2 of stars plus one, capped at eight. Popularity carries little weight. |
| 0 or 4 each | Preview listed and conventional 40-hex revision present. Five unusual 64-hex entries use a default branch link and receive no revision points. |
| 0 or 9 | Pinned recipe was retrieved and hashed. This rewards available evidence, introducing a known sampling bias. |
| 0–25 | Manual fit × 5. Priority 5 directly supports the crew, human decision or device story, 4 is a useful scoped integration, 3 is adjacent or redundant and 0 has no manual grade. |

The list prioritizes inspection. Its weights intentionally reward the audited sample. Use the full gallery filter to look for overlooked narrow tools. Execution, writes, credentials and network flags are lexical hints only. Inspect licensing, maintainer control, code, build chain, update channel, supported platforms, data flows and effective permissions separately. A high score cannot override a failed safety gate.

## First 20 integration notes

| Score | Type | Candidate and pinned recipe | Next check |
| ---: | --- | --- | --- |
| 90 | layout | [Cockpit · quaresc/cockpit](https://github.com/quaresc/cockpit/blob/cd37b48b16482b5ddd28d35716d98f8b5d6a5086/app/RECIPE.md) | Start with the Cockpit layout to align each agent with ticket, PR and CI. Check what the companion CLI reads. Reuse the information design in Alma. |
| 81 | mod | [Security Audit Kit · boraeresici/security-audit-kit](https://github.com/boraeresici/security-audit-kit/blob/86071d484636ba18c1649f46283afcbade563968/herdr/security-audit-kit/RECIPE.md) | Consider the existing-results view for defensive evidence. Keep execution disabled and review report provenance. |
| 80 | mod | [Sheepdog: voice for your agents · kccarlos/herdr-sheepdog](https://github.com/kccarlos/herdr-sheepdog/blob/bc5bb38a5e2e8cf5eb519b82dafa15d1235d266b/RECIPE.md) | Sheepdog is the voice handoff to test first. Start CLI-off, obtain consent and isolate each crew daemon. No paid call was tested. |
| 80 | mod | [skillshare · runkids/skillshare](https://github.com/runkids/skillshare/blob/e3c5e41678c732cc9fd05c3845639444579896ab/herdr/skillshare-mod/RECIPE.md) | Skillshare inventories project and global MCP, skills and hooks. Test with a throwaway home, pin revisions and disable global sync. |
| 80 | mod | [Kubernetes · jchen0824/herdr-mods](https://github.com/jchen0824/herdr-mods/blob/232363b54d953c2fcab684d8530bdb369c30f3bd/kube/RECIPE.md) | Wide Kubernetes browser. Restrict to namespace-scoped read permissions, hide secrets and redact logs. |
| 76 | layout | [Board · herdrdev/herdr-layout-examples](https://github.com/herdrdev/herdr-layout-examples/blob/0ec967640bf854ffb839e9af06c1e0c328bc9815/board/RECIPE.md) | Board links an agent card to a live terminal. Use this to test blocked work against the ticket board. Agent status and ticket status differ. |
| 75 | mod | [Sheepdog: software factory · kccarlos/herdr-sheepdog](https://github.com/kccarlos/herdr-sheepdog/blob/bc5bb38a5e2e8cf5eb519b82dafa15d1235d266b/gallery/factory/RECIPE.md) | Sheepdog factory decomposes a goal and describes automatic merges. Keep human signoff authoritative and disable automatic merging. |
| 75 | mod | [Cockpit review · quaresc/cockpit](https://github.com/quaresc/cockpit/blob/cd37b48b16482b5ddd28d35716d98f8b5d6a5086/packages/review/RECIPE.md) | Evaluate focused review beside a live terminal. Require a clean checkout and explicit human approval. |
| 75 | mod | [Brig sandboxes · brig-sh/herdr-brig-mod](https://github.com/brig-sh/herdr-brig-mod/blob/5168aa5bfc7e50ae55dd7f57a0b8d0dcb0245ec5/RECIPE.md) | Compare per-agent microVM isolation with the intended gVisor pod contract. Verify mount and egress policy. |
| 74 | mod | [Corgi · PR review · saefty/herdr-corgi-pr-review](https://github.com/saefty/herdr-corgi-pr-review/blob/2de8a3ac51fd00c072d2e413cdfff2858f8cd2e2/RECIPE.md) | Inspect risk-grouped diffs and architecture context. Check source egress and evidence links before sharing any code. |
| 72 | mod | [PR Inbox · Cerbrus/herdr-mods](https://github.com/Cerbrus/herdr-mods/blob/4f3bd0ffc27c92c3b49c4d5eba2c8a14ce34b6b1/pr-inbox/RECIPE.md) | Use the PR inbox split for waiting on me versus waiting on others. Restrict GitHub access to read-only pilot repos. |
| 68 | mod | [Orchestration · esharif20/herdr-software-factory](https://github.com/esharif20/herdr-software-factory/blob/d7fbfa44411f6d65f9ebf8027c57507c7a1d9af9/herdr/herdr-team/RECIPE.md) | Orchestration has Claude lanes and seat skill choices. Inspect transcript reads, broad write access and automatic permissions. Test Codex separately. |
| 66 | layout | [Mission · herdrdev/herdr-layout-examples](https://github.com/herdrdev/herdr-layout-examples/blob/0ec967640bf854ffb839e9af06c1e0c328bc9815/mission/RECIPE.md) | Mission is a useful cross-crew triage pattern. Restrict the CTO view to approved aggregates. |
| 65 | mod | [Cockpit browser · quaresc/cockpit](https://github.com/quaresc/cockpit/blob/cd37b48b16482b5ddd28d35716d98f8b5d6a5086/packages/browser/RECIPE.md) | Browser view candidate. Check per-workspace cookie isolation, navigation restrictions and localhost origins. |
| 64 | layout | [Omarchy Mobile · shafiqimtiaz/herdr-omarchy-mobile](https://github.com/shafiqimtiaz/herdr-omarchy-mobile/blob/ea00b269107a7c20a7e6dd2e83e3cf4437955209/RECIPE.md) | Study thumb targets and terminal legibility. A phone layout alone does not establish mobile app delivery. |
| 63 | mod | [Herdr Approval · iyk2h/herdr-approvals](https://github.com/iyk2h/herdr-approvals/blob/858faf004f3890402b56d306060c19de687910bc/RECIPE.md) | Borrow the manual Codex approval interaction only. Block timers and automated responses. Bind each decision to the exact request. |
| 62 | mod | [Tailscale Machines · Umupa/herdr-mods](https://github.com/Umupa/herdr-mods/blob/b66783519a5e84eaad822b174353083d3b766983/tailscale-machines/RECIPE.md) | Review Tailscale machine discovery as a node picker. Allow only approved devices and require short-lived pairing. Disable LAN enumeration. |
| 56 | mod | [Kubernetes · iml885203/herdr-mods](https://github.com/iml885203/herdr-mods/blob/9f272dd08326d1a2afca7e300976734f98fabf18/kubernetes/RECIPE.md) | Narrower Kubernetes browser for logs and workloads. Test with a disposable kind context, no production kubeconfig. |
| 56 | layout | [Call · herdrdev/herdr-layout-examples](https://github.com/herdrdev/herdr-layout-examples/blob/0ec967640bf854ffb839e9af06c1e0c328bc9815/call/RECIPE.md) | Call is a visual analogy for agent attention. It provides no evidence of actual media or Tavus. |
| 52 | mod | [Tailscale Machines · Umupa/herdr-tailscale-machines](https://github.com/Umupa/herdr-tailscale-machines/blob/c939b982c5fbc78286e8c5f8896beaf33794c90a/RECIPE.md) | Related Tailscale machine picker. Compare this repository to the other Umupa entry before choosing one. |

## Enterprise acceptance

1. Freeze a revision, independently review dependencies and permissions, verify its license, build offline if possible, and review changes before updates. The catalog's recipe hash alone does not cover binaries or linked scripts.
2. Use synthetic data in an unprivileged VM with restricted egress. Start with no ambient provider, GitHub or Kubernetes credentials. Test denied tools, missing consent, wrong crew, expired grants and a revoked device. Never use automatic approval or automatic merges.
3. For the phone test, [Sheepdog](https://github.com/kccarlos/herdr-sheepdog) documents an iPhone app and [Android browser access](https://sheepdog.top/docs/browser/#on-android). Test accessibility, disconnection, push, pairing and revocation on both devices. The Call recipe is a visual pattern, not a meeting provider.
4. Compare the experience with Alma using the same ticket under an identical workload. Record cold start, number of windows, wrong-context actions, time to evidence, reversible changes and usability. Keep theme-only mods outside the critical path.
