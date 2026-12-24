# Data ingestion and interchange in EasyGraph 1.6.3

Choose the representation before loading. A node table preserves isolates. An
edge table alone does not. Keep external IDs as strings unless the schema defines
another type. Record directedness, repeated-edge policy, attribute types and the
matrix/tensor row map alongside exported data.

## CSV node and edge tables

This example reads actual temporary CSV files, rejects unknown endpoints and
duplicate edges, and keeps `01` distinct from `1`. Replace rejection with explicit
aggregation if duplicate rows represent repeated observations. CSV has no type
schema. Parse only the columns declared numeric. [IO-001](#io-001)

```python
import csv
import math
import tempfile
from pathlib import Path
import easygraph as eg

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / "nodes.csv").write_text("id,kind\n01,person\n1,person\nsolo,person\n")
    (root / "edges.csv").write_text("source,target,cost\n01,1,2.5\n")
    G = eg.DiGraph()
    with (root / "nodes.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            node = row["id"]
            if not node or node in G.nodes:
                raise ValueError("Empty or duplicate node ID")
            G.add_node(node, kind=row["kind"])
    with (root / "edges.csv").open(newline="") as file:
        for row in csv.DictReader(file):
            u, v, cost = row["source"], row["target"], float(row["cost"])
            if u not in G.nodes or v not in G.nodes or G.has_edge(u, v):
                raise ValueError("Unknown endpoint or duplicate edge")
            if not math.isfinite(cost) or cost < 0:
                raise ValueError("Dijkstra requires finite nonnegative costs")
            G.add_edge(u, v, cost=cost)
    assert set(G.nodes) == {"01", "1", "solo"}
    assert eg.single_source_dijkstra(G, "01", weight="cost") == {"01": 0, "1": 2.5}
```

## GraphML and GML

Use `write_graphml` / `read_graphml` for typed scalar attributes and explicit
`node_type=str`. `write_gml` / `read_gml(label="label")` recover string labels.
Do not expect arbitrary Python objects, nested attributes or multigraph edge keys
to round-trip under this simple-graph recipe. GML reserves structural names such
as `id`, `label`, `source` and `target`. GraphML may add empty default-attribute
dictionaries to `G.graph`. Compare the intended metadata rather than byte identity. [IO-002](#io-002)

```python
import tempfile
from pathlib import Path
import easygraph as eg

G = eg.DiGraph()
G.graph["title"] = "example"
G.add_node("01", kind="person")
G.add_node("solo", kind="isolated")
G.add_edge("01", "target", weight=2.5)
with tempfile.TemporaryDirectory() as directory:
    for suffix, writer, reader in [
        ("graphml", eg.write_graphml, eg.read_graphml),
        ("gml", eg.write_gml, eg.read_gml),
    ]:
        path = str(Path(directory) / ("graph." + suffix))
        writer(G, path)
        restored = reader(path)
        assert restored.is_directed() and restored.nodes == G.nodes
        assert restored.edges == G.edges
        assert restored.graph["title"] == "example"
```

## Preserve NetworkX attributes explicitly

In the tested release, `eg.to_networkx` and `eg.from_networkx` preserve topology,
isolates, direction and graph metadata but drop **node and edge attributes**.
Weighted analysis can silently become unweighted after conversion. The diagnostic
in `scripts/interop_checks.py` records this specific deviation. A future fixed
version passes without requiring the old loss behavior. [IO-003](#io-003)

For simple graphs, copy all three attribute levels explicitly. This recipe
assumes string attribute keys that do not collide with method arguments or
reserved `node_attr` and `edge_attr` names. `deepcopy` also
prevents nested mutable attributes from becoming shared between graphs. Reject
multigraph input or design an edge-key mapping and aggregation policy first. [IO-004](#io-004)

```python
from copy import deepcopy
import networkx as nx
import easygraph as eg

G = eg.DiGraph()
G.graph["name"] = "example"
G.add_node("01", tags=["person"])
G.add_node("solo", tags=[])
G.add_edge("01", "other", weight=7)
N = nx.DiGraph() if G.is_directed() else nx.Graph()
N.graph.update(deepcopy(G.graph))
N.add_nodes_from((n, deepcopy(a)) for n, a in G.nodes.items())
N.add_edges_from((u, v, deepcopy(a)) for u, v, a in G.edges)
assert not N.is_multigraph()
R = eg.DiGraph() if N.is_directed() else eg.Graph()
R.graph.update(deepcopy(N.graph))
for node, attrs in N.nodes(data=True):
    R.add_node(node, **deepcopy(attrs))
for u, v, attrs in N.edges(data=True):
    R.add_edge(u, v, **deepcopy(attrs))
assert R.nodes == G.nodes and R.edges == G.edges and R.graph == G.graph
R.nodes["01"]["tags"].append("changed")
assert G.nodes["01"]["tags"] == ["person"]
```

## HIF hypergraphs and offline validation

`hif_to_hypergraph(hif=data)` accepts a dictionary. `filename=` accepts a JSON
file. It retains original nodes, edges and incidences in `custom_hif_*` fields.
Consequently a round-trip can preserve directional incidence metadata without
making the internal `Hypergraph` a directed-hypergraph algorithm implementation.
HIF permits omitted node and edge lists. Materialize both for this importer.
An incidence-only fixture failed its vertex-count assertion. Unknown incidence
endpoints are skipped when building the internal topology. Validate uniqueness,
endpoint membership and edge membership before calling it. Duplicate hyperedges
can merge in the internal object. Original cached HIF fields can also become stale
after topology edits. This recipe tests an unchanged import/export only. [IO-005](#io-005)

Export calls `_get_hif_validator()`, which may fetch a schema from GitHub and
continue after validation failure. An exported file is not proof of conformance.
The following offline fixture explicitly bypasses that remote validator and
checks only its declared structure. For production schema validation, obtain and
pin an approved local HIF schema, run its validator explicitly, and fail on errors. [IO-006](#io-006)

```python
import importlib
from unittest.mock import patch
import easygraph as eg

data = {
    "network-type": "undirected", "metadata": {"name": "example"},
    "nodes": [{"node": n} for n in ["a", "b", "solo"]],
    "edges": [{"edge": "e0", "weight": 2.0}],
    "incidences": [{"node": n, "edge": "e0"} for n in ["a", "b"]],
}
H = eg.hif_to_hypergraph(hif=data)
assert H.num_v == 3 and H.num_e == 1
assert H.incidence_matrix.toarray().tolist() == [[1], [1], [0]]
module = importlib.import_module("easygraph.utils.HIF")
with patch.object(module, "_get_hif_validator", return_value=lambda value: None):
    restored = eg.hypergraph_to_hif(H)
assert all(restored[key] == value for key, value in data.items())
```

## PyG and DGL

The 1.6.3 helpers `to_pyg`, `from_pyg`, `to_dgl`, `from_dgl` route through the
NetworkX converters above, so do not trust them to transfer features or weights.
PyG grouping arguments cannot recover attributes already dropped upstream.
DGL conversion also involves directed/multigraph conventions. Do not infer that
two directed arcs are two independent undirected observations. [IO-007](#io-007)

When constructing tensors, preserve an external-ID list, explicitly set
`num_nodes` (including isolates), use `torch.long` edge indices, align edge weights
to exactly those columns, and align feature/label/mask rows to the same ID map.
For an undirected message-passing graph, add both arcs for each non-loop edge.
Record whether the downstream model adds self-loops or normalizes weights.
Then use the installed PyG `Data` or DGL graph API after checking its version.
No PyG/DGL round-trip is claimed by these CPU fixtures. [IO-008](#io-008) See [graph learning](graph-learning.md).

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### IO-001

Recommendation · [csv — CSV File Reading and Writing 3.11, csv.DictReader and reader](https://docs.python.org/3.11/library/csv.html) · `classes/directed_graph.py:DiGraph.add_node L544–575` · `classes/directed_graph.py:DiGraph.add_edge L705–740` · Related `test_directed_graph.py::test_add_edge_and_attrs` (asserted, pass) · Check `check_csv_node_inventory`, `example:1`

### IO-002

Observation · `readwrite/graphml.py:read_graphml L240–310` · `readwrite/graphml.py:write_graphml_xml L66–118` · `readwrite/gml.py:read_gml L578–658` · `readwrite/gml.py:generate_gml L409–575` · Related `test_graphml.py::test_read_attribute_graphml` (asserted, pass) · Related `test_graphml.py::test_write_read_simple_directed_graphml` (asserted, skip) · Check `check_graphml_roundtrip`, `check_gml_roundtrip`, `example:2`

### IO-003

Deviation · `convert.py:to_networkx L292–324` · `convert.py:from_networkx L327–355` · Check `check_networkx_attribute_loss`

### IO-004

Recommendation · `convert.py:to_networkx L292–324` · `convert.py:from_networkx L327–355` · Check `check_networkx_explicit_copy`, `example:3`

### IO-005

Deviation · [Hypergraph Interchange Format online, README, required incidences and optional nodes and edges](https://github.com/HIF-org/HIF-standard) · `utils/HIF.py:hif_to_hypergraph L199–303` · `utils/HIF.py:hypergraph_to_hif L50–196` · Related `test_hif.py::test_hif_roundtrip_preservation` (asserted, unrun) · Check `probe_hif`

### IO-006

Limitation · `utils/HIF.py:_get_hif_validator L35–47` · `utils/HIF.py:hypergraph_to_hif L50–196` · Check `check_hif_offline_roundtrip`, `example:4`

### IO-007

Limitation · `convert.py:to_pyg L400–448` · `convert.py:from_pyg L451–507` · `convert.py:to_dgl L358–376` · `convert.py:from_dgl L379–397`

### IO-008

Recommendation · [torch_geometric.data.Data latest, Data.num_nodes warning](https://pytorch-geometric.readthedocs.io/en/latest/generated/torch_geometric.data.Data.html)
