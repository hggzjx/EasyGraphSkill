# EasyGraph Skill

**English** · [简体中文](README.zh-CN.md)

Use `$easygraph` in Codex to turn a network question into a graph model, runnable Python code and a checked result. The skill also helps diagnose EasyGraph errors, migrate existing analyses and estimate the cost of running them on a different backend.

**Skill v0.3.1** · **Python-EasyGraph 1.6.3** · [Agent instructions](SKILL.md) · [Validation results](VALIDATION.md)

## Install in Codex

For a new installation, clone this repository into the [Codex user skills directory](https://learn.chatgpt.com/docs/build-skills). Keep the folder name `easygraph` and the relative paths from `SKILL.md` intact.

```bash
git clone https://github.com/hggzjx/EasyGraphSkill.git "$HOME/.agents/skills/easygraph"
```

Activate your project's Python environment. Skip the first command if you already have the tested library version. The second command checks which package the interpreter actually imports.

```bash
python -m pip install "Python-EasyGraph==1.6.3"
python -B "$HOME/.agents/skills/easygraph/scripts/check_environment.py"
```

The Python package imports as `easygraph`. Review the code before running it. The [diagnostic scripts](scripts/) run locally without credentials or a model service and never install packages. Some examples require extra dependencies described in their topic guides.

## Try a four-node network

Paste this prompt into Codex. It requires no data files.

```text
$easygraph Create a directed graph with nodes A, B, C and D.
Travel costs are A → B = 2, B → C = 3 and A → C = 9.
Compute the minimum cost from A to every node. Return JSON with null
for unreachable nodes. Show the Python code and check the result.
```

The result should include all four nodes.

```json
{"A": 0, "B": 2, "C": 5, "D": null}
```

The route A → B → C costs 5, while the direct edge costs 9. D has no incident edges, so its cost is `null`. See the [shortest-path example](references/graph-analysis.md#construct-without-losing-graph-meaning) for the EasyGraph calls.

## Skill card

| Topic | What to expect |
| --- | --- |
| Inputs | Ask in English or Chinese. Share a question or existing code, the data and what nodes, edges and weights mean. Specify any required tools, data restrictions, backend and output format. |
| Outputs | The agent explains the graph model and metric, provides runnable code or a diagnosis, and maps computed results back to the original IDs. It reports assumptions, checks and any steps it could not run. |
| Interpretation | Network structure can identify people who connect groups. Establishing whether they influence others' behavior requires separate evidence. |
| Provenance | [hggzjx/EasyGraphSkill](https://github.com/hggzjx/EasyGraphSkill) is a community project. References to EasyGraph, NVIDIA and other projects imply no official review, signature or endorsement. |

The agent selects from [13 topic guides](references/) based on the question. You can also browse them by task.

- [Modeling](references/modeling-guide.md) and [metric selection](references/algorithm-selection.md) for deciding what to measure.
- [Social networks](references/social-network-analysis.md), [structural holes](references/structural-holes.md) and [communities](references/community-detection.md) for finding brokers and groups.
- [Hypergraphs](references/hypergraphs.md) and [data conversion](references/data-interop.md) for preserving group membership, identifiers and attributes.
- [Execution](references/execution.md) and [troubleshooting](references/troubleshooting.md) for checking backend support, memory use and unexpected results.

## Validation and maintenance

The [validation record](VALIDATION.md) covers the Linux x86-64 wheel for CPython 3.11. The v0.3.0 run recorded 32 passing checks and 7 known deviations in EasyGraph 1.6.3. Version 0.3.1 changed the skill description and retained these results. You can repeat the checks in your environment.

```bash
python -B "$HOME/.agents/skills/easygraph/scripts/smoke_check.py" --all
```

The HIF example bypasses the schema download, so it cannot establish schema compliance. Other platforms, large graphs, production training and GPU execution need separate tests. Running a language model on a GPU provides no evidence that EasyGraph used EGGPU.

When changing the supported library version, update the [source and version record](references/sources-and-versions.md) and repeat the documented checks. Keep the [task cases](evals/evals.json) and [bilingual trigger cases](evals/trigger-evals.json) out of runtime prompts. They contain expected answers for evaluation.
