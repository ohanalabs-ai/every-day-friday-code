# Customer layout interview

[Launch locally](http://127.0.0.1:43971/#layouts) · [Setup](../README.md) · [Interview screenshot](../walkthrough/07-layouts.png) · [All 966 layouts](../catalog/all-layouts.csv) · [All 1,941 mods](../catalog/all-mods.csv) · [Native captures](../herdr/README.md)

**Default to the live terminal and a visible hold reason.** Try Corral for a developer following one task and Agent HQ for a lead coordinating several roles. Test which one lets the customer find a blocked request, open the correct terminal and explain why a change needs review. For a group briefing, switch the same session to an office or presentation view. Keep [Archify](../intelligence/README.md) available in each case.

## Run a five-minute conversation

1. Choose **New interview**. Ask whether they spend most of their time finishing a ticket, watching a crew, locating a workspace or briefing someone. Ask how much motion and how much detail they want. Starting answers are examples. Keep fewer helpers preferred unless the customer can review the additional processes.
2. Show two contrasting options. Ask the customer to find the stalled Docker review, the repository it affects and the person who can release it. Record elapsed seconds, incorrect destinations and any accidental input in the feature interview notes. Fail a trial that sends an unintended keystroke or crosses a crew boundary.
3. Pick a layout variant to pin it. **Browse all 966 layouts** opens the full index. **Nominate** on any listing adds an extra candidate to this interview for investigation. Save other entries against the current reviewer's shortlist. **Export preference** produces an unsigned JSON with the selected revision and file digest when chosen, any nomination, the ranking, review questions and diagram identifiers. A nomination carries the source link and a recipe hash if available. It grants no permissions. Each layout interview belongs to one local browser. Export before starting another customer's interview. The Marcello and Santosh desktop ballots remain separate.
4. Verify the source and install in a fresh desktop profile before trying a layout by name. [Herdr setup and switch commands](../herdr/README.md). The browser never installs code. A new approval is needed for any change to execution rights. A layout preference must never select a different identity, credentials, tool grants, worktree or memory bank.

The fit score combines primary job (50), proximity to motion preference (20), proximity to desired detail (20) and setup effort (10). The evaluator assigns attributes from 1 to 5. A one-step mismatch on motion or density costs four points. If setup effort is ignored all options get the same ten points for it. These editorial estimates order a discussion. The [gallery screening](../HERDR.md) uses separate criteria. Neither score certifies software.

## Named candidates

| Candidate | Evidence here | Decision for Planeo |
| --- | --- | --- |
| [Corral](https://github.com/martinkozle/herdr-corral/tree/main) | Recipe and layout | Shortlist for a Principal. Compare ticket, PR and Claude or Codex worktree tracking. Confirm dragging a card cannot issue a merge. |
| [Agent HQ](https://github.com/dogancanyildiz/herdr-agent-hq/tree/main) | Recipe and layout | Shortlist for the Distinguished Engineer. Departments, agents and dependencies fit the brief. Review quota helpers and reads outside the workspace before connecting real providers. |
| [Control Tower](https://github.com/lcalmsky/herdr-control-tower/tree/main) | Recipe and layout | Four status lanes suit interruptions. Measure time to the oldest blocker. Inspect session access and make state readable without color. |
| [Sidebar Mods](https://github.com/jwu/herdr-sidebar-mods/tree/main) | Recipe and two layouts | Compare machine grouping for laptop and remote node. Mask sensitive hostnames, ports and paths before screen sharing. |
| [Herdr Office](https://github.com/rocalto/herdr-office/tree/master) | Recipe and layout | Trial a 3D handoff from a desk to a terminal. Check helper and GitHub grants, keyboard use and alternatives to motion. |
| [Officetime](https://github.com/Skaanning/officetime/tree/master) | [Ran in Herdr](../herdr/screens/office-full.png) | Best starting point for a visual team briefing. A desk group represents each space. Waffles already roams the office. The view takes the whole window. Keep a fast route back to the terminal. |
| [Orrery](https://github.com/isaacin42/herdr-layouts/tree/main/orrery) | [Ran in Herdr](../herdr/screens/orrery.png) | Try for showing blocked work alongside a terminal. Require a list alternative and retest at 25 seats. |
| [Darkroom](https://github.com/isaacin42/herdr-layouts/tree/main/darkroom) | [Ran in Herdr](../herdr/screens/darkroom.png) | The staging areas make review progress visible. Its [Pull handler](https://github.com/isaacin42/herdr-layouts/blob/73bf616382d6b5c0ae5f73edf3cd122c4f51cda9/darkroom/mods/darkroom/bay.js) can send Enter. Exclude from partner desktops until this is disabled. |
| [Afterhours](https://github.com/iampedii/afterhours/tree/main) | Recipe and two layouts | Keep the animated top bar idea. Review its system-audio helper separately. [Planeo activity](../herdr/screens/planeo.png) uses status data and optional motion only. No audio helper was run. |
| [Nostromo](https://github.com/no-complect/herdr-nostromo/tree/main) | Recipe and layout, external preview | Study how navigation and terminals coexist. Resolve licensing before reuse. No repository-wide redistribution grant was established in this review. |

[Archify for Herdr](https://github.com/bozoinc/archify-herdr-plugin) was assessed separately as an intelligence output. Its diagrams should follow the work across every layout.

## Optional appearance ideas

Backlog only. Consider a pet-friendly game studio with roaming dogs for the hypothetical Zynga exercise, formal suits and meeting rooms for the IBM example, or a San Francisco office for the Anthropic example. These are ideas from the brief. No affiliation, customer approval or brand rights are implied. Use neutral artwork, no logos, opt-in motion and an immediate return to the standard work surface. Keep these below terminal ownership, clear approvals, evidence, accessibility and recovery.

## Reproduce the review

[Ten pinned revisions](../evidence/verified/layouts.txt) · [12 file hashes, 10 recipes and review questions](layouts.js). From the review root use `python3 tools/layouts.py /path/to/new-cache --fetch` followed by `python3 tools/index.py`. This downloads metadata, recipes, layouts, previews and selected license files. It does not run gallery programs. Nine previews are included with upstream license texts in this directory. The photo of each actual test is stored separately under `herdr/screens`. Online previews for 915 of the 966 layouts are linked on demand. The other 51 have source entries. The full listing is a frozen gallery snapshot, including projects that did not receive manual evaluation.
