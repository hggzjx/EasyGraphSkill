# Select the question before the function

These starting conditions target Python-EasyGraph 1.6.3. Use `eg` for module
functions. G denotes a simple loop-free undirected graph, D a simple directed
graph and H a hypergraph. Check [validation](../VALIDATION.md) for tested scope.

| Question | Starting point | Interpretation and checks |
|---|---|---|
| How many contacts? | `G.copy().degree(weight=None)` | ID → count. Sum equals twice the edge count. [ALG-001](#alg-001) |
| How much interaction? | `G.copy().degree(weight="volume")` | ID → total. Check missing values before calling. [ALG-001](#alg-001) |
| Who belongs together by reachability? | `connected_components(G)`, `weakly_connected_components(D)`, `strongly_connected_components(D)` | Weak ignores direction. Strong requires mutual paths. Keep singletons. [ALG-002](#alg-002) |
| How many hops? | `single_source_bfs(G, source)` | G or D. Reachable distances with source zero. [ALG-003](#alg-003) |
| Lowest travel cost? | `single_source_dijkstra(D, source, weight="cost")` | Finite nonnegative costs. Reachable distances only. [ALG-004](#alg-004) |
| Who lies on shortest paths? | `betweenness_centrality(G, normalized=False)` | G or D. Vector, endpoints excluded by default. Use positive costs if weighted. [ALG-005](#alg-005) |
| Who reaches others quickly? | `closeness_centrality(D, weight=None)` | Outgoing paths with a reachability adjustment. A sink scores zero. [ALG-006](#alg-006) |
| Who receives prestige? | `pagerank(D, alpha=0.85, weight="strength")` | Nonnegative transition strengths. ID → probability, sum ≈ 1 for nonempty D. [ALG-007](#alg-007) |
| Do contacts know each other? | `clustering(G, weight=None)` | Local fraction of linked neighbor pairs. Zero below degree two. [ALG-008](#alg-008) |
| Who survives recursive pruning? | `k_core(G)` | Core-number vector. Use G without stored weights. [ALG-009](#alg-009) |
| Who has nonredundant contacts? | `constraint(G, weight=None)` and [checked effective size](structural-holes.md) | Equal ties. Keep undefined isolates separate. [ALG-010](#alg-010) |
| Which groups are densely connected? | `louvain_communities(G)` | Use finite positive strengths in `weight` with positive total. Check partition coverage and quality. [ALG-011](#alg-011) |
| Which events share ≥ s members? | `H.get_linegraph(s=s, weight=False)` | Graph on merged hyperedge indices. Check intersections and singletons. [ALG-012](#alg-012) |

## Interpret and verify

- Separate incoming attention from outgoing activity. Aggregate repeated contacts
  explicitly. Use fresh copies for each degree mode because of the undirected
  cache. Map score vectors via the measured graph's `node_index`. See
  [graph recipes](graph-analysis.md). [ALG-001](#alg-001) [ALG-005](#alg-005) [ALG-006](#alg-006) [ALG-009](#alg-009)
- Distinguish travel costs, tie strengths and transition probabilities. If
  choosing reciprocal strength, justify units and handle zeros first. Negative
  costs require a suitable algorithm with negative-cycle handling. Dijkstra can stop early with
  an invalid answer when given a target. On s→t=1, s→a=2, a→t=−3 it returns
  1 for t instead of −1. Full traversal raises ValueError on this fixture. [ALG-004](#alg-004) [ALG-007](#alg-007)
- Betweenness needs no group labels. HIS and MaxD need supplied communities.
  A k-core imposes a minimum internal degree after pruning and may be disconnected.
  See [social analysis](social-network-analysis.md) and
  [community detection](community-detection.md). [ALG-005](#alg-005) [ALG-009](#alg-009) [ALG-010](#alg-010)

## Check feasibility

One BFS scans reachable adjacency lists. Dijkstra maintains a heap. Exact
all-source centralities may repeat a traversal per node. Python PageRank uses
a dense matrix and a line graph can connect every pair of hyperedges. Estimate
resources before selecting an [execution path](execution.md). [ALG-013](#alg-013)

Verify a small case by hand and run the relevant checks. For untested calls
inspect the installed signature and source, exercise boundary cases and report
uncertainty. Keep scores with different normalizations separate.

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### ALG-001

API · [EasyGraph Tutorial 1.4.1, Degree and weighted Degree](https://easy-graph.github.io/docs/tutorial.html) · `classes/graph.py:Graph.degree L380–426` · `classes/directed_graph.py:DiGraph.in_degree L226–266` · `classes/directed_graph.py:DiGraph.out_degree L184–224` · Related `test_directed_graph.py::test_degrees` (asserted, pass) · Check `check_degree_modes`, `diagnose_degree_cache`

### ALG-002

API · `functions/components/connected.py:connected_components L58–81` · `functions/components/weakly_connected.py:weakly_connected_components L14–66` · `functions/components/strongly_connected.py:strongly_connected_components L14–100` · Check `check_components`, `check_weak_strong`

### ALG-003

API · `functions/path/path.py:single_source_bfs L192–195` · `functions/path/path.py:_single_source_bfs L198–214` · Related `test_path.py::test_single_source_bfs_no_target` (asserted, pass) · Check `check_paths`, `check_karate_bfs`

### ALG-004

Recommendation · [Dijkstra 1959, Problem 2](https://doi.org/10.1007/BF01386390) · [Newman 2001, §III, reciprocal tie strength](https://doi.org/10.1103/PhysRevE.64.016132) · `functions/path/path.py:single_source_dijkstra L217–251` · Check `check_paths`, `probe_negative`

### ALG-005

API · [Brandes 2001, §2, centrality indices](https://www.uni-konstanz.de/algo/publications/b-fabc-01.pdf) · `functions/centrality/betweenness.py:betweenness_centrality L18–135` · Check `check_centrality`

### ALG-006

API · `functions/centrality/closeness.py:closeness_centrality L26–105` · Check `check_directed_closeness`

### ALG-007

API · [Brin 1998, §2.1.1, PageRank calculation](https://snap.stanford.edu/class/cs224w-readings/Brin98Anatomy.pdf) · `functions/centrality/pagerank.py:pagerank L9–39` · `functions/centrality/pagerank.py:google_matrix L42–58` · Check `check_pagerank`, `check_weighted_pagerank`

### ALG-008

API · `functions/basic/cluster.py:clustering L443–559` · Check `check_triangle_and_core`

### ALG-009

API · [Batagelj 2003, §§2–3, core numbers and recursive deletion](https://arxiv.org/abs/cs/0310049) · `functions/core/k_core.py:k_core L20–72` · Check `check_triangle_and_core`

### ALG-010

Recommendation · `functions/structural_holes/evaluation.py:constraint L225–294` · `functions/structural_holes/evaluation.py:effective_size L86–177` · `functions/structural_holes/HIS.py:get_structural_holes_HIS L12–90` · `functions/structural_holes/MaxD.py:get_structural_holes_MaxD L56–147` · Check `check_constraint_star`, `check_effective_size_unit_weight_route`, `check_his_two_communities`, `check_maxd_bridge_ids`

### ALG-011

Recommendation · `functions/community/louvain.py:louvain_communities L12–93` · Check `check_louvain_node_coverage`, `check_louvain_normalized_weights`

### ALG-012

Recommendation · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463` · Check `check_hypergraph_line_threshold`

### ALG-013

Limitation · `functions/path/path.py:_single_source_bfs L198–214` · `functions/path/path.py:single_source_dijkstra L217–251` · `functions/centrality/betweenness.py:betweenness_centrality L18–135` · `functions/centrality/closeness.py:closeness_centrality L26–105` · `functions/centrality/pagerank.py:google_matrix L42–58` · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463`
