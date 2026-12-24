# Reproducible graph visualization

Use EasyGraph layouts and drawing primitives for small graph inspection. Preserve
node IDs in the position dictionary and use an explicit node order when assigning
colors or sizes. A visualization is not evidence of connectivity or an algorithm's
correctness. Report the numerical result separately.

## A headless, directed graph figure

`circular_position`, `random_position` and `kamada_kawai_layout` are EasyGraph
layout entry points. Do not invent `eg.spring_layout` from NetworkX familiarity.
For random placement, the actual keyword is `random_seed`. Fixed positions are
preferable when comparing changes to the same graph. [VIS-001](#vis-001)

```python
import os
os.environ["MPLBACKEND"] = "Agg"
import tempfile
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import easygraph as eg

G = eg.DiGraph()
G.add_nodes(["source", "middle", "target", "solo"])
G.add_edges_from([("source", "middle"), ("middle", "target")])
order = list(G.nodes)
pos = eg.circular_position(G)
assert set(pos) == set(order)
fig, ax = plt.subplots(figsize=(5, 4))
eg.draw_easygraph_nodes(G, pos, nodelist=order, node_size=500,
                       node_color="#66a3cc", ax=ax)
eg.draw_easygraph_edges(G, pos, edge_color="#555555", arrows=True, ax=ax)
for node in order:
    x, y = pos[node]
    ax.text(x, y + 0.10, str(node), ha="center", va="bottom")
ax.set_axis_off()
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "graph.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    assert path.is_file() and path.stat().st_size > 1000
plt.close(fig)
```

The temporary output is deleted at block completion. In a real task, save to the
user's requested artifact directory, and return that path. For publication output,
also export PDF/SVG and preserve the script, ID order, positions, labels and visual
encodings. Avoid automatic graph rewriting solely to make the picture attractive. [VIS-002](#vis-002)

## Version-specific drawing constraints

In the tested 1.6.3 wheel, one edge with the default `edge_color="k"` reaches a
numeric-color branch referencing an undefined `Number`. The fixture's explicit
hex color avoids that branch for its two edges. Other color-array and edge-count
combinations need their own check. [VIS-003](#vis-003)
If it recurs, report the exact traceback and use explicit Matplotlib edge artists
with the same positions, or fix the upstream import in an authorized development
checkout. Do not change the analytical graph.

The single-node branch of `circular_position` indexes `G.nodes[0]`, which is unsafe
for an arbitrary sole label. For a singleton, supply `{node: (0.0, 0.0)}` yourself. [VIS-004](#vis-004)
`random_position(G, random_seed=7)` provides another concrete positioning option.

## Hypergraphs and large graphs

`eg.draw_hypergraph(H, ...)` and `H.draw(...)` are hypergraph-specific entry points.
Inspect their signature and position conventions before using them. They are not
covered by the graph-rendering fixture. Clique expansion changes what edges mean.
Explain the choice before using it. A bipartite incidence plot can instead distinguish
vertex nodes from hyperedge nodes, with both ID maps included. [VIS-005](#vis-005)

For a large graph, select a documented induced subgraph, ego neighborhood or
community summary and report selection criteria and omitted counts. Preserve
isolates if relevant. Avoid all-pairs layouts until their cost is acceptable.
Community colors should identify membership. Arbitrary community labels do not
carry a ranking or quantitative scale.

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### VIS-001

API · [EasyGraph positioning 1.4.1, random_position and circular_position](https://easy-graph.github.io/docs/_modules/easygraph/functions/drawing/positioning.html) · `functions/drawing/positioning.py:random_position L20–51` · `functions/drawing/positioning.py:circular_position L54–89` · `functions/drawing/positioning.py:kamada_kawai_layout L207–289` · Related `test_positioning.py::test_circular_position` (call_only, unrun) · Check `example:1`

### VIS-002

Observation · `functions/drawing/drawing.py:draw_easygraph_nodes L303–451` · `functions/drawing/drawing.py:draw_easygraph_edges L454–880` · Check `example:1`

### VIS-003

Deviation · `functions/drawing/drawing.py:L673-L685` · Check `probe_color`, `example:1`

### VIS-004

Deviation · `functions/drawing/positioning.py:circular_position L54–89` · Check `probe_layout`

### VIS-005

Limitation · `functions/drawing/drawing.py:draw_hypergraph L33–137` · `classes/hypergraph.py:Hypergraph.draw L204–255`
