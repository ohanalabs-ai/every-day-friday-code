# Which reviewer should Planeo hire?

**Keep the single reviewer as the speed baseline.** Select specialists when their evidence or separate authority is necessary. The small local model missed too many known outcomes to approve work or hire agents without a policy check. Require a person to resolve uncertain assignments. The experiments below measure different things.

## Inputs and research decisions

The supplied text is a lead list from an AI summary. Several links were search icons. The following primary sources informed the test.

| Source | Decision |
| --- | --- |
| [OKF](https://okf.md/) and [Google Knowledge Catalog](https://cloud.google.com/blog/products/data-analytics/scale-okf-bundles-across-an-organization-with-knowledge-catalog) | Store roles in indexed Markdown, separate drafts and approved definitions, and maintain a reviewed change log. The local parser supports a small subset. It supplies neither tenant isolation nor a query service. |
| [Claude subagents](https://code.claude.com/docs/en/sub-agents) and [Codex skills](https://developers.openai.com/codex/skills/) | Use portable skills to ask for a plan. Keep actual tool grants and method selection under the host's control. Model hints in a roster do not provision adapters. |
| [Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator) and [Herdr](https://herdr.dev/) | Both inform the session lifecycle. Do not depend on a second desktop or an unverified shell command from the summary. Neither runner was installed by this test. |
| [Orchestra Research](https://github.com/Orchestra-Research/AI-Research-SKILLs) | A large domain library is a source for future reviews. No wholesale skill installation. Select by purpose and pin permissions and versions per role. |
| [Dynamic Role Assignment for Multi-Agent Debate](https://arxiv.org/abs/2601.17152) | The reported 74.8% is an upper improvement over uniform assignments in that study. It is not a PR speed estimate. Our debate mode uses one challenge and adjudication round. It does not reproduce their peer-scored assignment algorithm. Compare blind proposals and independent scores from two approved reviewers before considering that approach. |
| Suggested “JEV” | No specific reproducible package identified from the supplied sources. We use an inspectable prior and human escalation. |

Three [vendored references](vendor/) are inert text, accompanied by both MIT licenses. [Agentic Engineering Skills](https://github.com/g-shevchenko/agentic-engineering-skills/tree/36495504fdad820ac7399a41dfd2eac892d65bbe) supplies `restricted-tool-subagent` and `handoff`. [Context Engineering](https://github.com/muratcankoylan/Agent-Skills-for-Context-Engineering/tree/0129d834c3f03effb7567ab54560ab67c5aa4048) supplies `multi-agent-patterns`. The handoff reference informed the dependency transfer design. It was not independently benchmarked. No commands or permissions from those files are executed. Re-review provenance, license and scope before refreshing them.

## Recorded review comparison

[Raw responses and timings](evidence/review.jsonl) cover six synthetic changes repeated twice with a local Qwen3-0.6B Q8_0 and llama.cpp, four CPU threads, no paid provider. Each change tests a replica floor, image digest, CODEOWNERS, or a combination. Uppercase identifiers in the private case key denote actual violations. The model sees the rule and a line. Measure strict exact-set accuracy. Invalid output fails. An earlier prompt with an example label biased responses and was dropped before this recorded run.

| Review path | Exact | Invalid | Median seconds | Total reported input + output tokens |
| --- | ---: | ---: | ---: | ---: |
| Single | 2/12 | 0 | 0.371 | 1,098 |
| Fixed three | 2/12 | 0 | 0.768 | 2,502 |
| Selected specialists | 2/12 | 0 | 0.596 | 1,758 |
| Selected with two skill excerpts | 2/12 | 8 | 2.344 | 7,666 |

Selection here uses known change categories. The clock includes parallel model requests and aggregation, excluding actual hiring, discovery, CI and a Principal turn. Use seed 17, temperature zero and a total generation ceiling of 24 split equally. Methods are shuffled within each case. The skill variant prepends the opening sections of multi-agent-patterns and restricted-tool-subagent, 563 and 598 characters. No tool calls, Git writes or true PR resolution occur. Repeated cases are dependent. The six examples include only one all-clear case. Do not infer statistical significance, billing or general model performance.

**Staffing check.** [Six more prompts](evidence/staffing.jsonl) scored 0/6 strict exact matches both plain and with the full multi-agent-patterns skill. [Codex CLI](evidence/codex.json) 0.180.0 on a separate loopback Responses server tested the actual `planeo-staff` skill. Plain selected GitHub, Kubernetes and Docker. With the skill it chose just GitHub and Docker for a Dockerfile and CODEOWNERS change. Neither answer included a coordination method. A preliminary run also failed the output format. Codex warned about missing model metadata. The CLI experiment tests a local model, not ChatGPT. A separate authenticated attempt failed token refresh. Claude and hosted provider quality still need operator trials.

**Real PR.** [PR 1](https://github.com/ohanalabs-ai/compozy/pull/1) produced [a blocked plan](evidence/pr1.json). The roster can trace a PR but cannot own Python, shell, documentation or the unclassified JSON file. Those are candidate responsibilities for future experts. No automatic promotion. Filenames alone cannot validate content or determine all expertise.

## Reproduce

Use a trusted [llama.cpp b13741](https://github.com/ggml-org/llama.cpp/releases/tag/b13741) binary and [Qwen artifact](https://huggingface.co/Qwen/Qwen3-0.6B-GGUF/resolve/23749fefcc72300e3a2ad315e1317431b06b590a/Qwen3-0.6B-Q8_0.gguf) saved as `model.gguf`. The tested Linux x64 archive SHA-256 was `dda15a9f84e1ce4931411e67c59cda3fd79e599b293f6414f4fe41cd4bae6c00`. Verify the model before serving. Start one server per experiment. Use only trusted clients on this workstation.

```bash
echo '9465e63a22add5354d9bb4b99e90117043c7124007664907259bd16d043bb031  model.gguf' | shasum -a 256 -c -
llama-server -m model.gguf --port 18981 --host 127.0.0.1 -c 16384 -np 4 -t 4 --reasoning off --no-warmup
```

In a second terminal from `planeo/methods`, with Python 3.11+ and a new private destination, run the following.

```bash
export TRIAL="$(mktemp -d "$HOME/.planeo-eval.XXXXXXXX")"
python3 benchmark.py --rounds 2 --out "$TRIAL/review.jsonl"
python3 staffing_eval.py --out "$TRIAL/staffing.jsonl"
python3 run.py --job cases/shop.json --transport local --out "$TRIAL/shop"
```

The last command exercises the actual scheduler. It produced two reviews plus a summary locally. The model asserted compatibility without evidence. Treat every answer as a hypothesis. Stop the first server. For the isolated Codex test start `llama-server -m model.gguf --port 18982 --host 127.0.0.1 -c 12288 -np 1 -t 4 --reasoning off --no-warmup`. Use a vetted Codex CLI supporting these flags. Confirm that `command -v codex` resolves to an absolute executable. The runner uses fresh homes, disables web search and runs read-only.

```bash
export CODEX_BIN="$(command -v codex)" LAB_PORT=18982
for path in plain skill; do
  SKILL_LAB="$TRIAL/$path" bash codex.sh "$path" > "$TRIAL/$path.jsonl"
done
```

**Next acceptance gate.** Collect at least 30 distinct approved historical PRs spanning single-area, cross-repo, dependent and missing-role work. Freeze the same base, head, evidence and model for every arm. Randomize order, avoid cross-arm memory, and blind the human grader to method. Include all routing, model, queue, tool and retry time. Track time to a correct review, specialist recall, unnecessary hires, missed blockers, unsupported claims, human corrections, prompts, cached tokens and total spend. Test cold versus warm memory separately. Promote a method only after the team defines a quality floor, no additional missed critical issues or permission violations, and paired results that justify its cost. No live Rekorda, Graphify token savings, or production speedup was measured here.
