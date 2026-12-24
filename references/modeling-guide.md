# From records to relationships

Write down what one row asserts. Choose the population and decide which objects
must survive the transformation. Keep an event ledger through validation. These
are modeling choices for the task. [MOD-001](#mod-001)

| Observation | Suggested representation | Check |
|---|---|---|
| A follows or cites B | `eg.DiGraph`, A → B | Reversal changes who receives attention. [MOD-001](#mod-001) |
| A and B are friends | `eg.Graph`, one unordered pair | Two reciprocal records may double count. [MOD-001](#mod-001) |
| Transfers or repeated contacts | Keep event IDs, aggregate amounts or counts explicitly | Repeated simple edges update attributes. Verify multigraph support per operation. [MOD-002](#mod-002) |
| Author listed on paper | Typed author and paper vertices with incidence edges | Keep both ID domains and isolates. [MOD-003](#mod-003) |
| Joint authorship | Weighted pair projection | Pair counts lose team identity. [MOD-004](#mod-004) |
| Paper as a group event | `eg.Hypergraph` plus event IDs | Identical memberships in a group can merge. [MOD-005](#mod-005) |
| Dated contacts | Timestamped events and analysis windows | Static paths can violate time order. [MOD-006](#mod-006) |

## Model one publication table three ways

P1 lists A, B, C and P2 lists A, B. D has no paper. Use the incidence graph
to count publications and the projection to count shared papers. [MOD-003](#mod-003)
To ask whether teams share at least two people, compare the actual memberships.
Retain distinct publication IDs even when memberships coincide. [MOD-005](#mod-005)

```python
from collections import Counter
from itertools import combinations
import easygraph as eg

roster = ["A", "B", "C", "D"]
papers = {"P1": ["A", "B", "C"], "P2": ["A", "B"]}
incidence, pairs = eg.Graph(), eg.Graph()
incidence.add_nodes([("author", a) for a in roster])
pairs.add_nodes(roster)
shared = Counter()
for pid, people in papers.items():
    assert set(people) <= set(roster) and len(people) == len(set(people))
    paper = ("paper", pid)
    incidence.add_node(paper)
    for a in people:
        incidence.add_edge(("author", a), paper)
    shared.update(combinations(sorted(people), 2))
pairs.add_weighted_edges_from([(a, b, n) for (a, b), n in shared.items()])
assert incidence.degree(weight=None)[("author", "A")] == 2
assert len(incidence.edges) == 5 and len(pairs.edges) == 3
assert pairs["A"]["B"]["weight"] == 2 and pairs.degree(weight=None)["D"] == 0
```

All IDs here are strings. For mixed types use roster indices to order pairs.
A paper with k authors adds k(k−1)/2 pairs, so estimate the size before expanding.
Singletons add none. Choose a contribution per pair for k ≥ 2. [MOD-004](#mod-004)

- Count shared papers with 1 per pair. For a total of one unit per paper,
  use 2/(k(k−1)). These are alternative modeling choices. [MOD-004](#mod-004)
- For one unit per participating author across their partners, Newman's
  collaboration model assigns 1/(k−1) per pair. Sum across papers. [MOD-007](#mod-007)

## Validate before and after construction

- Reject missing endpoints and duplicate roster IDs. Keep `"01"` distinct
  from `"1"`. Tag mixed domains before dictionary construction where keys
  could compare equal, such as `True` and `1`. Decide whether unexpected IDs
  expand the roster. Distinguish unknown participation from zero activity. [MOD-003](#mod-003)
- Deduplicate repeated ingestion by event ID. State how zero, absent and missing
  costs differ. Minimum route cost and total traffic answer different questions.
  Trace a record through aggregation and check directed totals. [MOD-002](#mod-002)
- Specify time zone, interval boundaries and whether simultaneous contacts
  can relay a message. Hold the roster fixed or report changing denominators.
  Use time-respecting paths if chronology matters. [MOD-006](#mod-006)

Check event and node counts by type, isolates and sample memberships. See
[interchange](data-interop.md) and [hypergraphs](hypergraphs.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### MOD-001

Recommendation · [EasyGraph Tutorial 1.4.1, Directed graph example with G_c](https://easy-graph.github.io/docs/tutorial.html) · `classes/directed_graph.py:DiGraph.add_edge L705–740` · `classes/graph.py:Graph.add_edge L828–866` · Related `test_directed_graph.py::test_neighbors_and_preds` (asserted, pass) · Check `check_weak_strong`

### MOD-002

Recommendation · `classes/graph.py:Graph.add_edges_from L942–1004` · `classes/directed_graph.py:DiGraph.add_edges_from L814–877` · `functions/path/path.py:single_source_dijkstra L217–251`

### MOD-003

Recommendation · [EasyGraph Tutorial 1.4.1, Add weighted edges and isolated node 6](https://easy-graph.github.io/docs/tutorial.html) · `classes/graph.py:Graph.add_nodes L699–751` · `classes/graph.py:Graph.degree L380–426` · Check `example:1`, `check_csv_node_inventory`

### MOD-004

Recommendation · [Newman 2001, §III, weighted collaboration networks](https://doi.org/10.1103/PhysRevE.64.016132) · `classes/graph.py:Graph.add_weighted_edges_from L1038–1068` · Check `example:1`

### MOD-005

API · `classes/hypergraph.py:Hypergraph.add_hyperedges L419–490` · `classes/base.py:BaseHypergraph._add_hyperedge L444–468` · Check `check_hypergraph_merge_sum`

### MOD-006

Theory · [Holme 2005, §II, Preliminaries](https://arxiv.org/abs/cond-mat/0410313)

### MOD-007

Theory · [Newman 2001, §III, Eq. (2) and Fig. 6](https://doi.org/10.1103/PhysRevE.64.016132)
