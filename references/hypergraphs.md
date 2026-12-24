# Hypergraphs in Python-EasyGraph 1.6.3

Use a hypergraph when each record represents a group interaction. Check that
PyTorch imports and `eg.Hypergraph` is callable. These examples cover CPU
construction and analysis. Test GPU, learning and serialization separately.
[HG-001](#hg-001)

## Preserve vertex and hyperedge identities

Use `e_list=` because the second positional slot is `v_property`. Map unique
external vertex IDs to `0..num_v-1` and retain isolates in that inventory.
Reject unknown IDs or out-of-range indices before construction. [HG-002](#hg-002)

```python
import easygraph as eg

external_ids = ["alice", "bob", "carol", "dave", "isolated"]
to_index = {node: index for index, node in enumerate(external_ids)}
if len(to_index) != len(external_ids):
    raise ValueError("Duplicate external vertex IDs")
external_edges = [["alice", "bob", "carol"], ["carol", "dave"]]
edges = [[to_index[node] for node in edge] for edge in external_edges]
H = eg.Hypergraph(num_v=len(external_ids), e_list=[row[:] for row in edges], merge_op="sum")
edge_list, edge_weights, edge_properties = H.e
incidence = H.incidence_matrix
assert incidence.shape == (5, 2)
assert incidence.getrow(to_index["isolated"]).nnz == 0
```

Copy the nested list when you need the original records. In 1.6.3 the
constructor can replace each row with a sorted tuple of distinct vertices.
Preserve order and repeated participants in the event ledger. [HG-014](#hg-014)

Unpack `H.e` as **three items** despite the two-item return annotation.
For a freshly constructed single group, save `external_ids[i]` for row `i`
and decode `H.e[0][j]` for column `j`. Verify the nonzero rows of each
incidence column against that map. Merging can change the number of columns.
[HG-003](#hg-003)

## Choose what becomes a projected node

For positive integer `s`, the s-line graph joins distinct hyperedges sharing
at least `s` vertices. The dual criterion joins vertices in at least `s`
shared hyperedges. Aksoy et al. define the s-line graph on hyperedges of
size **at least s**. [HG-004](#hg-004)

EasyGraph projects the full incidence matrix. A smaller hyperedge can
remain as an isolated node. State which universe you use before counting
components or normalizing scores. For the paper's convention, filter by
size and preserve the original column IDs. [HG-005](#hg-005)

For **hyperedge components**, set `weight=False` explicitly and use ordinary
graph components. The three columns below form a path at `s=1`. At `s=2`,
only columns 0 and 1 share enough vertices. Column 2 remains a singleton.
[HG-006](#hg-006)

```python
import easygraph as eg

H = eg.Hypergraph(num_v=5, e_list=[[0, 1, 2], [1, 2, 3], [3, 4]], merge_op="sum")
L = H.get_linegraph(s=2, weight=False)
assert set(L.nodes) == {0, 1, 2}
assert {frozenset((u, v)) for u, v, _ in L.edges} == {frozenset([0, 1])}
parts = {frozenset(c) for c in eg.connected_components(L)}
assert parts == {frozenset([0, 1]), frozenset([2])}
edge_records = {i: tuple(edge) for i, edge in enumerate(H.e[0])}
assert edge_records[2] == (3, 4)

# EasyGraph also keeps a column whose hyperedge is smaller than s.
small = eg.Hypergraph(num_v=4, e_list=[[0, 1, 2], [1, 2, 3], [3]], merge_op="sum")
projected = small.get_linegraph(s=2, weight=False)
assert 2 in projected.nodes and not projected[2]
```

For **vertex components**, use `get_clique_expansion(s=2, weight=False)`
on a fresh copy of the example hypergraph. The only edge is `(1,2)`.
Vertices 0, 3 and 4 remain isolated. [HG-007](#hg-007)

## Avoid threshold and cache errors

- Rebuild the hypergraph before changing `s` or `weight` for vertex
  projections. The adjacency and clique caches omit these parameters.
  The clique builder adds nonzero pairs without their magnitudes.
  [HG-008](#hg-008)
- On the example at `s=2`, `get_linegraph(weight=True, s=2)` keeps the
  overlap-one edge and three zero-weight loops. Inspect edge sets, weights
  and loops before using a weighted projection. [HG-009](#hg-009)
- `s_connected_components` uses the weighted line graph for edges and omits
  `s` for vertices. Both routes collapse this example into one component at
  `s=2` even with `return_singletons=True`. Use the explicit unweighted
  projections above. [HG-010](#hg-010)

## Map hyperedge scores back to records

`s_betweenness` and `s_closeness` score line-graph nodes. Map their sequences
through `L.node_index` to **hyperedge IDs**, then join to `H.e[0]`. The
middle hyperedge in this three-node path has betweenness 1. [HG-011](#hg-011)

```python
import math
import easygraph as eg

H = eg.Hypergraph(num_v=5, e_list=[[0, 1, 2], [1, 2, 3], [3, 4]])
L = H.get_linegraph(s=1, weight=False)
raw = eg.s_betweenness(H, s=1, weight=False)
assert len(raw) == H.num_e == 3
scores = {edge_id: raw[index] for edge_id, index in L.node_index.items()}
assert math.isclose(scores[1], 1.0)
assert math.isclose(scores[0], 0.0) and math.isclose(scores[2], 0.0)
records = [(tuple(H.e[0][i]), scores[i]) for i in L.nodes]
assert records[1] == ((1, 2, 3), 1.0)
```

The wrappers pass `weight` only to the projection. For weighted shortest
paths define how overlap becomes distance and pass a verified distance key
to ordinary centrality. Also check `s_eccentricity` before adapting it.
Its `edges` argument is unused and `source=0` takes the all-sources branch.
[HG-012](#hg-012)

## Choose how to merge repeated hyperedges

Construction defaults to `merge_op="mean"` and `add_hyperedges` defaults
to `"sum"`. Specify the operation at both stages. Within a group, reversed
vertex order can identify the same hyperedge. Here the weights 2 and 3
combine into 5. Keep an external event map if individual occurrences matter.
[HG-013](#hg-013)

```python
import easygraph as eg

H = eg.Hypergraph(num_v=4, e_list=[[0, 1], [1, 0], [1, 2]],
                 e_weight=[2, 3, 7], merge_op="sum")
edges, weights, properties = H.e
actual = {frozenset(e): w for e, w in zip(edges, weights)}
assert H.num_e == 2 and len(properties) == 2
assert actual == {frozenset([0, 1]): 5.0, frozenset([1, 2]): 7.0}
assert H.incidence_matrix.getrow(3).nnz == 0
```

Run `python scripts/smoke_check.py --hypergraph` for the CPU checks and
`python scripts/inspect_api.py Hypergraph.get_linegraph --probe` for a
projection example. See the [source record](sources-and-versions.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### HG-001

API · [EasyHypergraph 1.4.1, Overview and Installation](https://easy-graph.github.io/docs/hypergraph.html) · `classes/hypergraph.py:L14-L23` · `classes/hypergraph.py:Hypergraph.__init__ L54–104` · Check `check_hypergraph`

### HG-002

API · [EasyHypergraph 1.4.1, Examples, Basic Properties and Operations of Hypergraph](https://easy-graph.github.io/docs/hypergraph.html) · `classes/hypergraph.py:Hypergraph.__init__ L54–104` · `classes/base.py:BaseHypergraph.v L525–530` · `classes/hypergraph.py:Hypergraph.add_hyperedges L419–490` · Related `test_hypergraph.py::test_empty` (asserted, pass) · Check `example:1`

### HG-003

Observation · [EasyHypergraph 1.4.1, Examples, Basic Properties and Operations of Hypergraph](https://easy-graph.github.io/docs/hypergraph.html) · `classes/hypergraph.py:Hypergraph.e L670–681` · `classes/hypergraph.py:Hypergraph.incidence_matrix L988–1015` · `classes/hypergraph.py:Hypergraph.add_hyperedges L419–490` · Related `test_hypergraph.py::test_empty` (asserted, pass) · Related `test_hypergraph.py::test_init` (asserted, pass) · Check `check_hypergraph`, `check_hypergraph_external_ids`, `example:1`

### HG-004

Theory · [Aksoy 2020, Definitions 5 and 7, dual hypergraph and s-line graph](https://link.springer.com/article/10.1140/epjds/s13688-020-00231-0)

### HG-005

Observation · [Aksoy 2020, Definitions 5 and 7, dual hypergraph and s-line graph](https://link.springer.com/article/10.1140/epjds/s13688-020-00231-0) · `classes/hypergraph.py:Hypergraph.incidence_matrix L988–1015` · `classes/hypergraph.py:Hypergraph.edge_adjacency_matrix L1096–1114` · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463` · Check `example:2`

### HG-006

Observation · `classes/hypergraph.py:Hypergraph.edge_adjacency_matrix L1096–1114` · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463` · Check `check_hypergraph_line_threshold`, `example:2`

### HG-007

Observation · `classes/hypergraph.py:Hypergraph.adjacency_matrix L1074–1094` · `classes/hypergraph.py:Hypergraph.get_clique_expansion L2465–2500` · Check `check_hypergraph_clique_threshold`

### HG-008

Limitation · `classes/hypergraph.py:Hypergraph.adjacency_matrix L1074–1094` · `classes/hypergraph.py:Hypergraph.get_clique_expansion L2465–2500`

### HG-009

Deviation · [Aksoy 2020, Definitions 5 and 7, dual hypergraph and s-line graph](https://link.springer.com/article/10.1140/epjds/s13688-020-00231-0) · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463` · `classes/hypergraph.py:Hypergraph.edge_adjacency_matrix L1096–1114` · Check `diagnose_hypergraph_weighted_s2`

### HG-010

Deviation · `classes/hypergraph.py:Hypergraph.s_connected_components L2506–2562` · `classes/hypergraph.py:Hypergraph.get_linegraph L2437–2463` · `classes/hypergraph.py:Hypergraph.get_clique_expansion L2465–2500` · Check `diagnose_hypergraph_edge_components_s2`, `diagnose_hypergraph_node_components_s2`

### HG-011

Observation · `functions/hypergraph/centrality/s_centrality.py:s_betweenness L7–30` · `functions/hypergraph/centrality/s_centrality.py:s_closeness L33–48` · `functions/centrality/betweenness.py:betweenness_centrality L18–135` · `functions/centrality/closeness.py:closeness_centrality L26–105` · Check `check_hyperedge_centrality_mapping`, `example:3`

### HG-012

Limitation · `functions/hypergraph/centrality/s_centrality.py:s_betweenness L7–30` · `functions/hypergraph/centrality/s_centrality.py:s_closeness L33–48` · `functions/hypergraph/centrality/s_centrality.py:s_eccentricity L51–89`

### HG-013

API · [EasyHypergraph 1.4.1, Examples, Basic Properties and Operations of Hypergraph](https://easy-graph.github.io/docs/hypergraph.html) · `classes/hypergraph.py:Hypergraph.__init__ L54–104` · `classes/hypergraph.py:Hypergraph.add_hyperedges L419–490` · Related `test_hypergraph.py::test_init` (asserted, pass) · Related `test_hypergraph.py::test_add_and_merge_hyperedges` (asserted, pass) · Check `check_hypergraph_merge_sum`, `example:4`

### HG-014

Observation · `classes/base.py:BaseHypergraph._format_e_list L192–212` · `classes/hypergraph.py:Hypergraph.add_hyperedges L419–490` · Check `probe_hyperedge_input`, `example:1`
