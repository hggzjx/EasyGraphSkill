# Social network analysis from a decision

Specify the population, window and tie meaning. Separate messages, transactions,
declared contacts and joint memberships when they imply different mechanisms.
Include inactive roster members when the decision concerns the whole roster. [SOC-001](#soc-001)

| Decision | Suggested measure | Independent check |
|---|---|---|
| Identify key people | Degree for breadth, strength for volume, PageRank for incoming prestige | Show disagreements and cutoff ties. [SOC-002](#soc-002) |
| Describe groups | Supplied affiliations or a documented partition | Report sizes, mixing and component coverage. [SOC-003](#soc-003) |
| Find potential coordinators | Count distinct external teams and cross-team ties separately | Compare with betweenness and constraint. [SOC-003](#soc-003) |
| Evaluate fragility | Reachable pairs or largest component after removal | Compare the same survivors. [SOC-004](#soc-004) |
| Select outreach candidates | Unique audience under a stated model | Check overlap and disconnected regions. [SOC-005](#soc-005) |

## Compare connectors and fragility

Use known team labels for cross-team questions. Report label coverage,
unknown memberships and ties excluded from the denominator. Label any inferred
communities separately. [SOC-003](#soc-003)

In this example, count direct cross-team contacts. Then score the effect of
removing c on other actors. Before removal, paths between survivors may still
pass through c. After removal they cannot. [SOC-004](#soc-004)

```python
import easygraph as eg
from itertools import combinations

team = {"a": 1, "b": 1, "c": 1, "x": 2, "y": 2, "solo": 2}
G = eg.Graph()
G.add_nodes(list(team))
G.add_edges_from([("a", "b"), ("b", "c"), ("a", "c"), ("c", "x"), ("x", "y")])
cross = {u: sum(team[v] != team[u] for v in G[u]) for u in G.nodes}
assert {u for u, n in cross.items() if n} == {"c", "x"}
def reachable(graph, keep):
    return {frozenset(pair) for group in eg.connected_components(graph)
            for pair in combinations(set(group) & keep, 2)}
keep = set(team) - {"c"}
before = reachable(G, keep)
after = reachable(G.nodes_subgraph(from_nodes=list(keep)), keep)
assert len(before) == 6 and len(after) == 2 and len(before - after) == 4
assert set(G.nodes) == set(team)
```

Both c and x have cross-team contacts. Removing c reduces the number of
reachable survivor pairs from six to two. To scale this undirected calculation,
sum k(k−1)/2 per component using its **survivor count** k at each stage. [SOC-004](#soc-004)
For directed reachability count ordered pairs. Strong components alone omit
one-way reachability. [SOC-006](#soc-006)

## Recommend a shortlist

- For k seeds and one-hop coverage, define eligible candidates, audience,
  direction, whether seeds count, and a tie rule. At each step maximize the
  increase in the covered union. Compare with a degree shortlist on the same
  objective. This is a deterministic adaptation of marginal gain selection. [SOC-005](#soc-005)
- For diffusion, specify a process, probabilities where applicable and how
  expected spread was estimated. A coverage score alone cannot establish
  adoption or actual coordination. [SOC-007](#soc-007)
- Recheck sensitivity to an alternate window or weighting. On publication data
  compare [pairs](modeling-guide.md) with [events](hypergraphs.md) when large
  teams dominate. Report changes, sampling gaps and missing ties. Use original
  IDs or authorized pseudonyms with scores, reasons and cutoff ties. Omit
  unnecessary personal details. [SOC-001](#soc-001)

See [brokerage metrics](structural-holes.md) and [community analysis](community-detection.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### SOC-001

Recommendation · [Newman 2001, §III, weighted collaboration networks](https://doi.org/10.1103/PhysRevE.64.016132) · `classes/graph.py:Graph.add_nodes L699–751` · Check `example:1`

### SOC-002

Recommendation · [Brin 1998, §2.1.2, intuitive justification](https://snap.stanford.edu/class/cs224w-readings/Brin98Anatomy.pdf) · `classes/graph.py:Graph.degree L380–426` · `functions/centrality/pagerank.py:pagerank L9–39` · Check `check_degree_modes`, `check_weighted_pagerank`

### SOC-003

Recommendation · `classes/graph.py:Graph.neighbors L635–659` · `functions/community/louvain.py:louvain_communities L12–93` · `functions/structural_holes/evaluation.py:constraint L225–294` · Check `example:1`, `check_constraint_star`, `check_louvain_node_coverage`

### SOC-004

Observation · `functions/components/connected.py:connected_components L58–81` · `classes/graph.py:Graph.nodes_subgraph L1372–1405` · Related `test_connected.py::test_disconnected_graph` (asserted, pass) · Check `example:1`

### SOC-005

Recommendation · [Kempe 2015, p. 118, greedy hill climbing by marginal gain](https://theoryofcomputing.org/articles/v011a004/) · `classes/directed_graph.py:DiGraph.neighbors L459–484`

### SOC-006

API · `functions/components/strongly_connected.py:strongly_connected_components L14–100` · `functions/path/path.py:single_source_bfs L192–195` · Related `test_strongly_connected.py::test_disconnected_scc` (asserted, pass) · Check `check_weak_strong`

### SOC-007

Theory · [Kempe 2015, §2, diffusion models](https://theoryofcomputing.org/articles/v011a004/)
