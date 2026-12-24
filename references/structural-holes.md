# Structural holes in Python-EasyGraph 1.6.3

Choose the question first. Effective size describes nonredundant contacts,
constraint measures dependence on contacts and hierarchy describes how
concentrated that constraint is. Treat these as local structural indicators.
Claims about causal influence need separate evidence. [SH-001](#sh-001)

For spanning **specified communities**, Lou and Tang's HIS assigns scores
by community subset. MaxD targets the effect of removing a set of nodes on
flow between communities. [SH-002](#sh-002)

## Check node metrics on a star

`constraint(G, nodes=None, weight=None, n_workers=None)` and `effective_size`
share this signature and return dictionaries keyed by node ID. Check each
strength for missing, negative or nonfinite values before computing.
`mutual_weight` gives a missing attribute value 1 on an existing edge.
Retain isolated nodes and report undefined values as NaN. [SH-003](#sh-003)

For a simple undirected unweighted ego network with `n > 0` neighbors and
`t` edges **among those neighbors**, Borgatti's effective size is `n - 2*t/n`.
A three-leaf star has hub size 3. A triangle gives size 1 at every node.
[SH-004](#sh-004)

At the hub each direct share is `1/3` with zero indirect contribution, so
constraint is `3*(1/3)**2 = 1/3`. At a triangle vertex it is
`2*(1/2 + 1/4)**2 = 9/8`. Avoid clipping scores at 1. [SH-005](#sh-005)

**1.6.3 deviation.** With `weight=None`, the undirected shortcut returns 1
when the neighbors have no edges between them, including at this hub.
The star diagnostic records this failure. [SH-006](#sh-006)

For an unweighted model, assign explicit unit strengths on a fresh graph to
run the general formula. Keep genuine strengths when they carry information.
This route recovers the hub's expected values on the star. [SH-007](#sh-007)

```python
import math
import easygraph as eg

G = eg.Graph()
G.add_nodes(["hub", "a", "b", "c"])
for leaf in ["a", "b", "c"]:
    G.add_edge("hub", leaf, strength=1.0)
size = eg.effective_size(G, weight="strength")
constraint = eg.constraint(G, weight="strength")
assert set(size) == set(G.nodes)
assert math.isclose(size["hub"], 3.0)
assert math.isclose(constraint["hub"], 1 / 3)
```

`efficiency` divides effective size by degree. Guard zero denominators.
Serial and parallel branches can use different neighbor checks for directed
sinks. Retest directed, parallel and compiled paths separately. [SH-008](#sh-008)

## HIS and MaxD

Supply `C` as a list of at least two nonempty frozensets of existing node
IDs for this workflow. Document the community definition, membership order,
graph direction and weight key. Start with a connected undirected graph.
[SH-009](#sh-009)

- `get_structural_holes_HIS(G, C, epsilon=1e-4, weight="weight")` returns
  `(S, I, H)`. Read `I[node][i]` for community `C[i]` and `H[node][j]`
  for the subset `S[j]` of community indices. Deriving a top-k ranking
  requires an explicit scoring rule. [SH-010](#sh-010)
- With `c` communities HIS builds `2**c - c - 1` subsets. Require finite
  positive `epsilon`. Set an external time budget because the loop lacks
  an iteration cap. An isolate can trigger `max()` on empty adjacency.
  [SH-011](#sh-011)
- `get_structural_holes_MaxD(G, k, C)` maps one-based internal indices
  back to a list of original IDs. Internal degree calls use `"weight"`.
  The public call has no weight-key argument. Check `1 <= k <= len(G)`,
  output length, uniqueness and membership. [SH-012](#sh-012)

On two triangles joined by `c-d`, symmetry and the HIS update give bridge
score `x = 0.3*3 + 0.25*x = 1.2` and peripheral score `0.55*x = 0.66`.
Use tolerance because the function returns the previous iterate at
convergence. Accept either bridge endpoint for MaxD here. The fixture
checks IDs and scores only. [SH-013](#sh-013)

```python
import math
import easygraph as eg

G = eg.Graph()
G.add_edges_from([("a", "b"), ("b", "c"), ("c", "a"),
                  ("d", "e"), ("e", "f"), ("f", "d"), ("c", "d")])
C = [frozenset("abc"), frozenset("def")]
S, I, H = eg.get_structural_holes_HIS(G, C, epsilon=1e-6)
assert S == [(0, 1)] and set(I) == set(H) == set(G.nodes)
assert abs(H["c"][0] - 1.2) < 1e-5
assert abs(H["a"][0] - 0.66) < 1e-5
selected = eg.get_structural_holes_MaxD(G, 1, C)
assert len(selected) == len(set(selected)) == 1
assert set(selected) <= {"c", "d"}  # Either symmetric bridge endpoint is valid.
assert all(math.isfinite(H[node][0]) for node in G.nodes)
```

For `ICC`, `BICC` and `AP_BICC` the docstrings specify unweighted undirected
graphs. Verify disconnected distances and approximation parameters before
use. These selectors are outside the examples. [SH-014](#sh-014)

See the [source record](sources-and-versions.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### SH-001

Theory · [Burt 1992, Chapter 2, Formalizing the Argument, pp. 50–81](https://www.jstor.org/stable/j.ctv1kz4h78) · [EasyGraph: A Guide to Computing Classic Structural Hole Indicators 2023-10-19 (unversioned project guide), effective size, constraint and hierarchy](https://easy-graph.github.io/blog/jekyll/update/2023/10/19/structure_hole.html)

### SH-002

Theory · [Lou 2013, §§3.1–3.2, Algorithm 1 and Model Two](https://www.cs.tsinghua.edu.cn/__local/2/E6/AE/C5018D5767CB6F3BF862BB2735C_3191B229_86DA2.pdf?e=.pdf)

### SH-003

API · `functions/structural_holes/evaluation.py:constraint L225–294` · `functions/structural_holes/evaluation.py:effective_size L86–177` · `functions/structural_holes/evaluation.py:mutual_weight L9–18` · Check `check_constraint_star`

### SH-004

Theory · [Borgatti 1997, A Simpler Alternative](https://assets.noviams.com/novi-file-uploads/insna/Connections_Archive/1997_Volume_20__Issue_1-bf336411.pdf#page=40)

### SH-005

Observation · [EasyGraph: A Guide to Computing Classic Structural Hole Indicators 2023-10-19 (unversioned project guide), constraint](https://easy-graph.github.io/blog/jekyll/update/2023/10/19/structure_hole.html) · `functions/structural_holes/evaluation.py:constraint L225–294` · `functions/structural_holes/evaluation.py:local_constraint L300–312` · `functions/structural_holes/evaluation.py:normalized_mutual_weight L25–45` · Check `check_constraint_star`, `check_triangle_structural_metrics`

### SH-006

Deviation · [Borgatti 1997, A Simpler Alternative](https://assets.noviams.com/novi-file-uploads/insna/Connections_Archive/1997_Volume_20__Issue_1-bf336411.pdf#page=40) · `functions/structural_holes/evaluation.py:effective_size L86–177` · Check `diagnose_effective_size_star`

### SH-007

Recommendation · `functions/structural_holes/evaluation.py:effective_size L86–177` · `functions/structural_holes/evaluation.py:redundancy L77–83` · `functions/structural_holes/evaluation.py:constraint L225–294` · Check `check_effective_size_unit_weight_route`, `example:1`

### SH-008

Limitation · `functions/structural_holes/evaluation.py:efficiency L180–209` · `functions/structural_holes/evaluation.py:constraint L225–294` · `functions/structural_holes/evaluation.py:compute_constraint_of_nodes L212–222` · `functions/structural_holes/evaluation.py:effective_size L86–177` · `functions/structural_holes/evaluation.py:effective_size_parallel L48–58`

### SH-009

Recommendation · `functions/structural_holes/HIS.py:get_structural_holes_HIS L12–90` · `functions/structural_holes/HIS.py:initialize L93–111` · `functions/structural_holes/MaxD.py:get_structural_holes_MaxD L56–147` · `functions/structural_holes/MaxD.py:get_community_kernel L9–53`

### SH-010

API · [Lou 2013, §3.1, Algorithm 1](https://www.cs.tsinghua.edu.cn/__local/2/E6/AE/C5018D5767CB6F3BF862BB2735C_3191B229_86DA2.pdf?e=.pdf) · `functions/structural_holes/HIS.py:get_structural_holes_HIS L12–90` · `functions/structural_holes/HIS.py:initialize L93–111` · Check `check_his_two_communities`

### SH-011

Limitation · `functions/structural_holes/HIS.py:get_structural_holes_HIS L12–90` · `functions/structural_holes/HIS.py:update_I_H L132–146` · `functions/structural_holes/HIS.py:is_convergence L149–154`

### SH-012

API · `functions/structural_holes/MaxD.py:get_structural_holes_MaxD L56–147` · `functions/structural_holes/MaxD.py:get_community_kernel L9–53` · Check `check_maxd_bridge_ids`

### SH-013

Observation · `functions/structural_holes/HIS.py:get_structural_holes_HIS L12–90` · `functions/structural_holes/HIS.py:initialize L93–111` · `functions/structural_holes/HIS.py:update_P L114–129` · `functions/structural_holes/HIS.py:update_I_H L132–146` · `functions/structural_holes/MaxD.py:get_structural_holes_MaxD L56–147` · Check `check_his_two_communities`, `check_maxd_bridge_ids`, `example:2`

### SH-014

Limitation · `functions/structural_holes/ICC.py:ICC L84–133` · `functions/structural_holes/ICC.py:BICC L136–207` · `functions/structural_holes/ICC.py:AP_BICC L210–295`
