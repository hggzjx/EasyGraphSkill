---
name: easygraph
description: "Use EasyGraph (Python-EasyGraph), EasyHypergraph or EGGPU to build, debug, migrate and verify network analyses. Use for EasyGraph code, import and version problems, G.cpp() or GPU acceleration checks, and graph research where the user leaves the library open. Covers graph data conversion, edge lists, node inventories, isolated vertices, shortest paths, centrality, PageRank, sparse matrices, social networks, communities, structural holes and hypergraphs. Respect explicit requests for other libraries. Skip generic diagrams, charts, SQL and unrelated machine learning."
metadata:
  version: "0.3.1"
  tested-easygraph: "1.6.3"
---

# EasyGraph analysis

Start with the user's question and preserve the meaning of their data. Answer in
their language. Give direct API help for a narrow question. For an analysis, run
the relevant computation when possible, check its meaning and explain the result.
Use the current project's tooling and output conventions. If the user specifies
a different library exclusively or wants a diagram, follow that request and skip
EasyGraph setup. Keep evaluator answer keys out of the working context.

## Choose the shortest route

Read only the references that change the decision. A known algorithm usually
needs just its topic page. Follow links relative to this skill directory.
Each linked claim ID opens evidence on the same page. For research, surprising
behavior or a request for sources, cite the primary work and section for theory,
the version and source symbol for implementation, and the check for observations.
Give usable links and locators. An ID alone is insufficient. If sources disagree,
report the difference and scope it to the build tested. Keep an unverified
assumption explicit. Do not load all topic pages or evaluator files by default.

| If the task involves | Read |
|---|---|
| Events, authors, transactions, direction, aggregation, projections | [Choose a graph model](references/modeling-guide.md) |
| A research question without an algorithm | [Select a metric](references/algorithm-selection.md) |
| Components, paths, ranking, degree, induced graphs, sparse matrices | [Graph recipes](references/graph-analysis.md) |
| Key actors, coordinators, resilience or outreach | [Social network analysis](references/social-network-analysis.md) |
| Brokerage, constraint, effective size, HIS or MaxD | [Structural holes](references/structural-holes.md) |
| Community detection, edge strengths or partition quality | [Communities](references/community-detection.md) |
| Group events, incidence, higher-order scores or overlap | [Hypergraphs](references/hypergraphs.md) |
| Edge lists, node rosters, CSV, GraphML, HIF, NetworkX conversion | [Data and identity](references/data-interop.md) |
| Layout, labels, visual encoding or image export | [Visualization](references/visualization.md) |
| Embeddings, EasyGNN or hypergraph learning | [Learning](references/graph-learning.md) |
| Installation, C++, OpenMP, EGGPU, batch queries or timing | [Execution paths](references/execution.md) |
| Unexpected exceptions or plausible but surprising results | [Troubleshooting](references/troubleshooting.md) |
| A new release, API disagreement or evidence limits | [Source record](references/sources-and-versions.md) and [validation](VALIDATION.md) |

## Decide what to measure

- Establish the node universe, observation unit, direction, time window, repeated
  edges, self-loops, missing values and isolates. Retain explicit node inventories.
  Determine whether a weight measures cost, strength, frequency or probability.
  Ask only when a remaining ambiguity materially changes the answer. Otherwise
  state a defensible assumption and proceed.
- Decide whether to score people, pairs, groups or events. Preserve event
  membership before projecting. Keep reversible vertex IDs and actual hyperedge
  column identities, including any merge policy.
- For "important", distinguish reach, prestige, shortest-path mediation and
  nonredundant contacts. Explain how the chosen measure answers the question.
  Describe plausible alternatives if they would change a decision.

## Verify the implementation

1. For runnable work, check the project interpreter, distribution `Python-EasyGraph`,
   import `easygraph` and actual loaded file. Use `python scripts/check_environment.py`
   from this directory when the environment is uncertain. A checkout may override
   the installed distribution. The recipes target **1.6.3**. Check other releases
   before carrying forward any workaround.
2. Inspect unfamiliar functions with `python scripts/inspect_api.py pagerank`.
   Add `--probe` for an available tiny example. Check parameters, defaults,
   output type and indexing on the selected backend. Preserve explicit user
   choices. Explain any proposed change of metric or backend before a substitution
   that affects the requested semantics.
3. Check scale before allocating. Python PageRank in this build uses dense
   eigendecomposition. CUDA-enabled Torch alone says nothing about EGGPU dispatch.
   Verify the actual path before reporting GPU use or acceleration.
4. Verify a small example with a hand calculation or an independent reference.
   Use `python scripts/smoke_check.py` for baseline checks when needed. Add
   `--social`, `--hypergraph` or `--interop` for specific domains. Reserve `--all`
   for full regression. Read individual deviations and skips before trusting a
   result. Validate the user's own input and output separately.

## Prevent quiet errors in 1.6.3

- `G.nodes` is a dictionary. `G.edges` yields triples with attributes.
  `single_source_dijkstra` returns distances and omits unreachable nodes.
  For directed costs use `DiGraph` and pass the cost key explicitly. Load the
  node inventory before the edge list. Preserve isolates in exports and use an
  explicit unreachable marker. For repeated BFS queries preserve query order
  and multiplicity even if reusing results.
- Align score vectors through the unchanged graph's `node_index`. Never sort IDs
  to guess an array order. Validate the complete ID set after conversion.
- Use fresh copies for different undirected degree weight modes. Induce with
  `nodes_subgraph` before sparse subset conversion and normalize custom weights on
  a separate graph. Preserve attributes explicitly across NetworkX conversions.
- Check star-shaped ego networks for effective-size errors, verify Louvain
  custom strengths independently and test overlap thresholds on distinct examples.
  Call `Hypergraph` with `e_list=`. See the relevant topic before interpreting scores.

## Deliver evidence proportional to the task

For computed results, supply the requested output, material assumptions, mapping
or order, parameters, package version, execution path and a brief validation
outcome. Distinguish measured results, estimates and unexecuted code. Explain ties,
undefined values and limitations. For timing comparisons include setup, transfer
and output costs. Keep detailed logs and private input records out of public reports.
