# Community detection in Python-EasyGraph 1.6.3

Use Louvain for a **disjoint partition**. It moves nodes locally to improve
modularity, aggregates communities and repeats. Multiple partitions can score
similarly. Treat the result as a heuristic grouping. A claim of statistical
significance needs a separate null model and test. [COM-001](#com-001)

## Choose the output and record the order

- `louvain_communities(G, weight="weight", threshold=2e-5)` returns the final
  list of sets. `louvain_partitions(G, weight="weight", threshold=1e-7)` yields
  levels. Set the same threshold to compare the two. Neither public call takes
  `seed` or `resolution`. [COM-002](#com-002)
- The 1.4.1 notes describe shuffling. In 1.6.3 `_one_level` iterates over
  `list(G.nodes)` with the shuffle commented out. Record insertion order,
  repeat with reordered input and compare sets and scores. [COM-003](#com-003)
- Check that each node occurs exactly once, including isolates. An edgeless
  graph yields one singleton per node. The upstream weighted test checks the
  union of nodes only. Verify the objective separately. [COM-004](#com-004)

## Preserve strengths in a separate graph

On this four-cycle, passing `weight="strength"` directly gives `{a,b}/{c,d}`
with weighted modularity `-9/22`. Internal calculations read the literal
`"weight"` key. The diagnostic tests this specific failure. [COM-005](#com-005)

Copy finite positive strengths into `"weight"` on a fresh simple undirected
graph. For topology alone, copy every edge with `weight=1`. Passing `None`
can leave existing weights in use. The copy below yields `{a,d}/{b,c}` with
`Q = 9/22` and preserves the input. [COM-006](#com-006)

```python
import math
import easygraph as eg

source = eg.Graph()
source.add_weighted_edges_from([("a", "b", 1), ("b", "c", 10),
                               ("c", "d", 1), ("d", "a", 10)], weight="strength")
G = eg.Graph()
G.add_nodes(list(source.nodes))
for u, v, data in source.edges:
    value = data["strength"]
    if not math.isfinite(value) or value <= 0:
        raise ValueError("This recipe requires finite positive strengths")
    G.add_edge(u, v, weight=value)
parts = eg.louvain_communities(G, weight="weight")
assert {frozenset(c) for c in parts} == {frozenset("ad"), frozenset("bc")}
assert sum(map(len, parts)) == len(set().union(*parts)) == 4
assert set().union(*parts) == set(source.nodes)
# Q uses two internal edges of weight 10 and degree 22 per community.
Q = 2 * (10 / 22 - (22 / 44) ** 2)
assert math.isclose(Q, 9 / 22)
assert all("weight" not in data for _, _, data in source.edges)
```

## Check the objective independently

For a loop-free undirected graph, let `m` be total edge weight counted once.
For each community let `L` be its internal edge weight counted once and `K`
its sum of weighted degrees, including ties outside the community. Grouping
the terms of Blondel et al. Eq. (1) gives
`Q = sum(L/m - (K/(2*m))**2)` over communities. [COM-007](#com-007)

Check coverage and disjointness first. Require `m > 0` for this recipe.
`eg.modularity` divides by zero on an empty graph. For two triangles joined
by one edge, each triangle has `L=3` and `K=7`, giving `Q=5/14` for that
partition. [COM-008](#com-008)

```python
import math
import easygraph as eg

G = eg.Graph()
G.add_edges_from([("a", "b"), ("b", "c"), ("c", "a"),
                  ("d", "e"), ("e", "f"), ("f", "d"), ("c", "d")])
C = [set("abc"), set("def")]
expected = 2 * (3 / 7 - (7 / 14) ** 2)
assert math.isclose(expected, 5 / 14)
assert math.isclose(eg.modularity(G, C, weight=None), expected)
```

## Limits

- Even with the literal key, `_one_level` initializes community totals from
  neighbor counts while updates use weighted degrees. Directed gain branches
  are inactive. Recheck any new weighted case independently. Preserve direction
  and validate a directed method separately. The examples exclude self-loops,
  negative weights, multigraphs and performance claims. [COM-009](#com-009)
- For overlapping memberships inspect `SLPA` or `BMLPA` and their parameters.
  For reachability use components. Check each algorithm's output and randomness
  before adapting the partition assertions. [COM-010](#com-010)

See the [source record](sources-and-versions.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### COM-001

Theory · [Blondel 2008, §2, Method, pp. 4–5](https://arxiv.org/pdf/0803.0476)

### COM-002

API · [easygraph.functions.community.louvain module 1.4.1, louvain_communities and louvain_partitions signatures](https://easy-graph.github.io/docs/reference/easygraph.functions.community.louvain.html) · `functions/community/louvain.py:louvain_communities L12–93` · `functions/community/louvain.py:louvain_partitions L96–171` · Related `test_louvian.py::test_louvain_partitions_progressive_size` (asserted, pass)

### COM-003

Limitation · [easygraph.functions.community.louvain module 1.4.1, louvain_communities, Notes](https://easy-graph.github.io/docs/reference/easygraph.functions.community.louvain.html) · [Blondel 2008, §2, first phase, p. 4](https://arxiv.org/pdf/0803.0476) · `functions/community/louvain.py:_one_level L174–293`

### COM-004

Observation · `functions/community/louvain.py:louvain_communities L12–93` · Related `test_louvian.py::test_louvain_communities_weighted` (asserted, pass) · Related `test_louvian.py::test_louvain_communities_empty_graph` (asserted, pass) · Check `check_louvain_node_coverage`

### COM-005

Deviation · [Blondel 2008, §1, Eq. (1)](https://arxiv.org/pdf/0803.0476) · `functions/community/louvain.py:louvain_partitions L96–171` · `functions/community/louvain.py:_one_level L174–293` · Check `diagnose_louvain_strength`

### COM-006

Recommendation · `functions/community/louvain.py:louvain_partitions L96–171` · `functions/community/louvain.py:_one_level L174–293` · Check `check_louvain_normalized_weights`, `example:1`

### COM-007

Theory · [Newman 2004, Eq. (5), unweighted modularity](https://arxiv.org/pdf/cond-mat/0308217) · [Blondel 2008, §1, Eq. (1) and weight definitions](https://arxiv.org/pdf/0803.0476)

### COM-008

Observation · `functions/community/modularity.py:modularity L9–75` · Related `test_modularity.py::test_undirected_modularity` (asserted, pass) · Related `test_modularity.py::test_empty_graph` (asserted, pass) · Check `check_modularity_analytic`, `example:2`

### COM-009

Limitation · `functions/community/louvain.py:_one_level L174–293` · `functions/community/louvain.py:louvain_partitions L96–171`

### COM-010

Recommendation · `functions/community/LPA.py:SLPA L86–169` · `functions/community/LPA.py:BMLPA L326–409` · `functions/components/connected.py:connected_components L58–81`
