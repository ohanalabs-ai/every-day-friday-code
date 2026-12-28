from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
rows=json.loads((root/'catalog/gallery.js').read_text().removeprefix('window.gallery=').rstrip(';\n'))
body="""# Herdr enterprise evaluation queue

**Try Board and Cockpit for the operator workflow, Skillshare for inventory, Sheepdog for voice and Mission for triage.** Retain Alma as the native host. A Herdr App mod expects the Herdr App runtime. A working hc terminal does not give Alma its mod system. Test these candidates in a separate disposable Herdr App installation. Lift interaction patterns into the native desk or connect through a documented, scoped interface. A direct load into Alma has not been demonstrated.

[Public gallery](https://herdr.dev/gallery/) · [Mods](https://herdr.dev/gallery/?type=mods) · [Full ranking](catalog/ranking.csv) · [Recipe hashes](catalog/reviewed.json)

## What was searched

The [gallery client](https://herdr.dev/live/gallery.js) uses two indexes. The [mods snapshot](https://assets.herdr.dev/mods/index.json) at 2026-12-28 04:30 UTC includes 1,941 listings. The [layout snapshot](https://assets.herdr.dev/layouts/index.json) at 2026-12-27 18:00 UTC includes 966. The downloaded versions are [mods.json](catalog/mods.json) and [layouts.json](catalog/layouts.json). These are separate generation times. The gallery publisher reports no truncation and skipped 252 mod and 58 layout source records. The coverage claim is all 2,907 published entries in these snapshots. It excludes skipped repositories, unlisted work, community posts and subsequent changes.

The screening uses title and blurb for all entries. Thirty-five selected recipe files were fetched at the recorded revisions. The digest and source are retained. Twenty integration notes reflect targeted reading of recipes. This was not a full code audit or a runtime test of those mods. No remote preview image, installer or gallery code is loaded by the decision app.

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
"""
for r in rows:
    if r["note"]:
        body+=f"| {r['score']} | {r['type']} | [{r['name']} · {r['repo']}]({r['url']}) | {r['note']} |\n"
body+="""
## Enterprise acceptance

1. Freeze a revision, independently review dependencies and permissions, verify its license, build offline if possible, and review changes before updates. The catalog's recipe hash alone does not cover binaries or linked scripts.
2. Use synthetic data in an unprivileged VM with restricted egress. Start with no ambient provider, GitHub or Kubernetes credentials. Test denied tools, missing consent, wrong crew, expired grants and a revoked device. Never use automatic approval or automatic merges.
3. For the phone test, [Sheepdog](https://github.com/kccarlos/herdr-sheepdog) documents an iPhone app and [Android browser access](https://sheepdog.top/docs/browser/#on-android). Test accessibility, disconnection, push, pairing and revocation on both devices. The Call recipe is a visual pattern, not a meeting provider.
4. Compare the experience with Alma using the same ticket under an identical workload. Record cold start, number of windows, wrong-context actions, time to evidence, reversible changes and usability. Keep theme-only mods outside the critical path.
"""
(root/'HERDR.md').write_text(body)
