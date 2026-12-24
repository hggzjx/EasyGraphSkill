# Graph analysis in Python-EasyGraph 1.6.3

Use these recipes for Python `Graph` and `DiGraph`. Check [execution](execution.md)
before changing backends.

## Construct without losing graph meaning

Load the roster first to keep isolates and preserve IDs such as `"01"`.
Use `add_edges_from` for pairs or `(u, v, {"weight": value})` triples.
`add_edges` accepts a separate attribute list. Repeated simple edges update
attributes. Aggregate events deliberately and preserve direction. [GA-001](#ga-001)

For minimum total cost, validate finite nonnegative lengths before running
Dijkstra. A strength needs a justified cost model. Check for missing costs
because the implementation substitutes 1. [GA-002](#ga-002)

```python
import easygraph as eg

G = eg.DiGraph()
G.add_nodes(["source", "via", "target", "isolated"])
G.add_weighted_edges_from([
    ("source", "via", 2.0),
    ("via", "target", 3.0),
    ("source", "target", 9.0),
], weight="cost")
distances = eg.single_source_dijkstra(G, "source", weight="cost")
assert distances == {"source": 0, "via": 2, "target": 5}
all_costs = {v: distances.get(v) for v in G.nodes}
assert all_costs["isolated"] is None
```

Without a target, `single_source_dijkstra` returns distances keyed by reachable
nodes. Use a verified path-producing API or track predecessors for actual
routes. On this graph the cheapest cost is 5 and the fewest hops is 1. [GA-003](#ga-003)

## Components and induced matrices

Use `connected_components` on undirected graphs. On directed graphs
`weakly_connected_components` ignores direction and
`strongly_connected_components` requires mutual reachability. Compare sets
of original IDs including singletons, independent of group order. [GA-004](#ga-004)

```python
import easygraph as eg

G = eg.Graph()
G.add_nodes(["outside", "z", "a", "isolated"])
G.add_weighted_edges_from([("outside", "z", 9), ("z", "a", 2)])
components = list(eg.connected_components(G))
order = ["isolated", "a", "z"]
if len(set(order)) != len(order):
    raise ValueError("Duplicate matrix node IDs")
if not set(order).issubset(G.nodes):
    raise ValueError("Unknown requested nodes")
S = G.nodes_subgraph(from_nodes=order)
A = eg.to_scipy_sparse_array(S, nodelist=order, weight="weight")
assert A.toarray().tolist() == [[0, 0, 0], [0, 0, 2], [0, 2, 0]]
assert {"isolated"} in components
# The rows and columns are exactly 'order'. Preserve it with the matrix.
# For a directed graph, row is the source and column is the target.
```

In 1.6.3 a strict subset passed as `nodelist` calls the missing `G.subgraph`
method. Induce first with `nodes_subgraph`, which uses a set internally.
Pass a complete, unique, nonempty order for that subgraph. Preserve it with
the matrix. [GA-005](#ga-005)

The 1.6.3 sparse converter reads the literal `"weight"` even for `weight=None`
or a custom key. Normalize a separate simple graph for the desired meaning.
Here missing costs default to 1. Reject them earlier if required. [GA-006](#ga-006)

```python
import easygraph as eg

G = eg.DiGraph()
G.add_nodes(["outside", "z", "a", "isolated"])
G.add_edge("outside", "z", cost=7)
G.add_edge("z", "a", cost=3, weight=99)
G.add_edge("a", "z", weight=8)  # No cost. This example chooses a default of 1.
order = ["isolated", "a", "z"]
weight_key = "cost"  # None means every edge contributes 1.
S = G.nodes_subgraph(from_nodes=order)
C = eg.DiGraph() if S.is_directed() else eg.Graph()
C.add_nodes(order)
for u, v, attributes in S.edges:
    value = 1 if weight_key is None else attributes.get(weight_key, 1)
    C.add_edge(u, v, weight=value)
A = eg.to_scipy_sparse_array(C, nodelist=order, weight="weight")
assert A.toarray().tolist() == [[0, 0, 0], [0, 0, 1], [0, 3, 0]]
assert G["z"]["a"] == {"cost": 3, "weight": 99}
```

## PageRank and node scores

PageRank models prestige transmitted along directed links. [GA-007](#ga-007)
Python `pagerank(G, alpha=0.85, weight=None)` defaults to equal ties and
returns an ID-keyed dictionary. Use finite nonnegative transition strengths.
Missing named strengths default to 1. Zero-sum rows receive uniform mass.
Python uses dense NumPy eigendecomposition, so estimate memory first. [GA-008](#ga-008)

```python
import easygraph as eg

G = eg.Graph()
G.add_weighted_edges_from([("z", "middle", 2), ("middle", "a", 1)])
ranks = eg.pagerank(G, alpha=0.85, weight="weight")
raw = eg.betweenness_centrality(G, weight=None, normalized=False)
between = {node: float(raw[index]) for node, index in G.node_index.items()}
raw_close = eg.closeness_centrality(G, weight=None)
closeness = {node: float(raw_close[index]) for node, index in G.node_index.items()}
assert between == {"z": 0, "middle": 1, "a": 0}
assert closeness["middle"] == 1 and set(ranks) == set(G.nodes)
assert abs(sum(ranks.values()) - 1) < 1e-8 and ranks["z"] > ranks["a"]
```

Betweenness apportions credit among tied shortest paths. This example excludes
endpoints and counts unordered pairs without normalization. Use strictly positive
costs for weighted betweenness. [GA-009](#ga-009)

Betweenness and closeness return lists despite dictionary docstrings. Map by
the **same unchanged graph's** `node_index`. Check length and ID coverage.
If another backend gives a dictionary, validate its keys directly. [GA-010](#ga-010)

## Reverse paths with isolates

For directed closeness, Python follows outgoing paths. If r other nodes are
reachable among N total nodes and their distances sum to S, the result is
r²/((N−1)S) when S > 0, and zero when S = 0. [GA-011](#ga-011)

For incoming closeness, reverse all edges on a new graph and retain isolates.
The tested `DiGraph` lacks the docstring's `reverse()`. A strict `sources`
subset can raise `KeyError` during all-node assembly. When feasible, compute
the whole vector and filter afterward. [GA-012](#ga-012)

```python
import easygraph as eg

D = eg.DiGraph()
D.add_nodes(["s", "m", "t", "alone"])
D.add_edges_from([("s", "m"), ("m", "t")])
R = eg.DiGraph()
R.add_nodes(list(D.nodes))
R.add_edges_from([(v, u, dict(a)) for u, v, a in D.edges])
values = eg.closeness_centrality(R, weight=None)
incoming = {v: values[i] for v, i in R.node_index.items()}
assert incoming["s"] == incoming["alone"] == 0
assert abs(incoming["t"] - 4/9) < 1e-9
```

## Degree, clustering and cores

- `Graph.degree()` defaults to `weight="weight"` and caches the first result
  across weight modes. Use a fresh `G.copy()` for each mode. For N > 1,
  `degree_centrality` calls default degree and divides by N−1. Verify the
  weighting before interpreting it as a fraction of contacts. [GA-013](#ga-013)
- On simple loop-free undirected graphs, `eg.clustering(G, weight=None)`
  maps IDs to 2t/(d(d−1)) for d ≥ 2 neighbors with t edges among them,
  otherwise zero. State whether the mean includes isolates. [GA-014](#ga-014)
- `eg.k_core(G)` returns core numbers in node-index order. It calls default
  degree, so use a loop-free simple graph without stored weights. Keep nodes
  scoring at least k for the k-core. [GA-015](#ga-015)

See [communities](community-detection.md), [structural holes](structural-holes.md)
and [file conversion](data-interop.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### GA-001

API · [EasyGraph Tutorial 1.4.1, Add weighted edges](https://easy-graph.github.io/docs/tutorial.html) · `classes/graph.py:Graph.add_nodes L699–751` · `classes/graph.py:Graph.add_edges_from L942–1004` · `classes/directed_graph.py:DiGraph.add_edges L762–812` · `classes/directed_graph.py:DiGraph.add_edges_from L814–877` · Related `test_directed_graph.py::test_add_edges_with_attrs` (asserted, pass) · Check `example:1`, `example:5`

### GA-002

Recommendation · [Dijkstra 1959, Problem 2, minimum total length](https://doi.org/10.1007/BF01386390) · `functions/path/path.py:single_source_dijkstra L217–251`

### GA-003

API · `functions/path/path.py:single_source_dijkstra L217–251` · `functions/path/path.py:single_source_bfs L192–195` · Related `test_path.py::test_multi_source_dijkstra_matches_single` (asserted, pass) · Check `check_paths`, `example:1`

### GA-004

API · [EasyGraph Tutorial 1.4.1, Connected components](https://easy-graph.github.io/docs/tutorial.html) · `functions/components/connected.py:connected_components L58–81` · `functions/components/weakly_connected.py:weakly_connected_components L14–66` · `functions/components/strongly_connected.py:strongly_connected_components L14–100` · Related `test_connected.py::test_disconnected_graph` (asserted, pass) · Related `test_weakly_connected.py::test_unconnected_nodes` (asserted, pass) · Related `test_strongly_connected.py::test_disconnected_scc` (asserted, pass) · Check `check_components`, `check_weak_strong`, `example:2`

### GA-005

Limitation · [EasyGraph Tutorial 1.4.1, Subgraph of given nodes](https://easy-graph.github.io/docs/tutorial.html) · `utils/convert_to_matrix.py:to_scipy_sparse_array L18–143` · `classes/graph.py:Graph.nodes_subgraph L1372–1405` · Check `check_subgraph_matrix`, `example:2`, `probe_sparse`

### GA-006

Limitation · `utils/convert_to_matrix.py:to_scipy_sparse_array L18–143` · Check `check_sparse_weight_normalization`, `example:3`, `probe_sparse`

### GA-007

Theory · [Brin 1998, §§2.1.1–2.1.2](https://snap.stanford.edu/class/cs224w-readings/Brin98Anatomy.pdf)

### GA-008

API · `functions/centrality/pagerank.py:pagerank L9–39` · `functions/centrality/pagerank.py:google_matrix L42–58` · `utils/convert_to_matrix.py:to_numpy_array L423–604` · Related `test_pagerank.py::test_directed_graph` (asserted, pass) · Check `check_pagerank`, `check_weighted_pagerank`, `example:4`

### GA-009

API · [Brandes 2001, §§2–4, shortest paths and accumulation](https://www.uni-konstanz.de/algo/publications/b-fabc-01.pdf) · `functions/centrality/betweenness.py:betweenness_centrality L18–135` · `functions/centrality/betweenness.py:_rescale L138–158` · `functions/centrality/betweenness.py:_single_source_dijkstra_path L185–220` · Check `check_centrality`, `example:4`

### GA-010

Observation · `functions/centrality/betweenness.py:betweenness_centrality L18–135` · `functions/centrality/closeness.py:closeness_centrality L26–105` · `classes/graph.py:Graph.node_index L252–264` · Related `test_betweenness.py::test_single_node_graph` (asserted, pass) · Related `test_closeness.py::test_single_node_graph` (asserted, pass) · Check `example:4`, `check_centrality`

### GA-011

API · `functions/centrality/closeness.py:closeness_centrality L26–105` · `functions/path/path.py:single_source_bfs L192–195` · Check `check_directed_closeness`, `example:5`

### GA-012

Limitation · `functions/centrality/closeness.py:closeness_centrality L26–105` · `classes/directed_graph.py:DiGraph.add_edges_from L814–877` · Check `example:5`, `probe_closeness`

### GA-013

Deviation · [EasyGraph Tutorial 1.4.1, Degree and weighted Degree](https://easy-graph.github.io/docs/tutorial.html) · `classes/graph.py:Graph.degree L380–426` · `classes/graph.py:Graph.copy L1347–1370` · `functions/centrality/degree.py:degree_centrality L7–35` · Check `diagnose_degree_cache`, `check_degree_modes`

### GA-014

API · `functions/basic/cluster.py:clustering L443–559` · Related `test_cluster.py::test_path` (asserted, pass) · Related `test_cluster.py::test_k5` (asserted, pass) · Check `check_triangle_and_core`

### GA-015

API · [Batagelj 2003, §§2–3, cores and recursive deletion](https://arxiv.org/abs/cs/0310049) · `functions/core/k_core.py:k_core L20–72` · Related `test_k_core.py::test_k_core_clique` (asserted, pass) · Check `check_triangle_and_core`
