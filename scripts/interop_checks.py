"""Offline interoperation contracts for Python-EasyGraph; functions accept eg."""

import csv
import importlib
import io
import json
import math
import tempfile
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch


def check_csv_node_inventory(eg):
    graph = eg.DiGraph()
    for row in csv.DictReader(io.StringIO("id,kind\n01,person\n1,person\nsolo,person\n")):
        assert row["id"] and row["id"] not in graph.nodes
        graph.add_node(row["id"], kind=row["kind"])
    for row in csv.DictReader(io.StringIO("source,target,cost\n01,1,2.5\n")):
        u, v = row["source"], row["target"]
        value = float(row["cost"])
        assert u in graph.nodes and v in graph.nodes and math.isfinite(value)
        assert not graph.has_edge(u, v)
        graph.add_edge(u, v, cost=value)
    assert set(graph.nodes) == {"01", "1", "solo"}
    assert graph["01"]["1"]["cost"] == 2.5
    assert eg.single_source_dijkstra(graph, "01", weight="cost") == {"01": 0, "1": 2.5}


def _attributed_graph(eg):
    graph = eg.DiGraph()
    graph.graph["title"] = "fixture"
    graph.add_node("01", kind="person")
    graph.add_node("1", kind="person")
    graph.add_node("solo", kind="isolated")
    graph.add_edge("01", "1", weight=2.5)
    return graph


def _assert_roundtrip(original, restored):
    assert restored.is_directed()
    assert dict(restored.nodes) == dict(original.nodes)
    assert restored.graph["title"] == original.graph["title"]
    assert restored.edges == original.edges


def check_graphml_roundtrip(eg):
    graph = _attributed_graph(eg)
    with tempfile.TemporaryDirectory(prefix="eg-graphml-") as directory:
        path = str(Path(directory) / "graph.graphml")
        eg.write_graphml(graph, path)
        _assert_roundtrip(graph, eg.read_graphml(path, node_type=str))


def check_gml_roundtrip(eg):
    graph = _attributed_graph(eg)
    with tempfile.TemporaryDirectory(prefix="eg-gml-") as directory:
        path = str(Path(directory) / "graph.gml")
        eg.write_gml(graph, path)
        _assert_roundtrip(graph, eg.read_gml(path, label="label"))


def check_networkx_explicit_copy(eg):
    import networkx as nx

    original = _attributed_graph(eg)
    original.nodes["01"]["tags"] = ["kept"]
    converted = nx.DiGraph()
    converted.graph.update(deepcopy(original.graph))
    converted.add_nodes_from((n, deepcopy(a)) for n, a in original.nodes.items())
    converted.add_edges_from((u, v, deepcopy(a)) for u, v, a in original.edges)
    restored = eg.DiGraph()
    restored.graph.update(deepcopy(converted.graph))
    for node, attrs in converted.nodes(data=True):
        restored.add_node(node, **deepcopy(attrs))
    for u, v, attrs in converted.edges(data=True):
        restored.add_edge(u, v, **deepcopy(attrs))
    _assert_roundtrip(original, restored)
    restored.nodes["01"]["tags"].append("new")
    assert original.nodes["01"]["tags"] == ["kept"]
    assert converted.nodes["01"]["tags"] == ["kept"]


def check_hif_offline_roundtrip(eg):
    data = {
        "network-type": "undirected", "metadata": {"name": "fixture"},
        "nodes": [{"node": name} for name in ["01", "1", "solo"]],
        "edges": [{"edge": "e0", "weight": 2.0}],
        "incidences": [{"node": name, "edge": "e0"} for name in ["01", "1"]],
    }
    graph = eg.hif_to_hypergraph(hif=data)
    assert graph.num_v == 3 and graph.num_e == 1
    assert graph.incidence_matrix.toarray().tolist() == [[1], [1], [0]]
    module = importlib.import_module("easygraph.utils.HIF")
    # This fixture tests structure/metadata, not remote-schema conformance.
    with patch.object(module, "_get_hif_validator", return_value=lambda value: None):
        with tempfile.TemporaryDirectory(prefix="eg-hif-") as directory:
            path = Path(directory) / "graph.hif.json"
            output = eg.hypergraph_to_hif(graph, filename=path)
            assert json.loads(path.read_text()) == output
    for key in ("nodes", "edges", "incidences", "metadata", "network-type"):
        assert output[key] == data[key], key


def check_networkx_attribute_loss(eg):
    """Return a known-deviation note only for the exact observed loss pattern."""
    import networkx as nx

    original = _attributed_graph(eg)
    nx_graph = eg.to_networkx(original)
    nx_input = nx.DiGraph()
    nx_input.graph.update(deepcopy(original.graph))
    nx_input.add_nodes_from((n, deepcopy(a)) for n, a in original.nodes.items())
    nx_input.add_edges_from((u, v, deepcopy(a)) for u, v, a in original.edges)
    eg_graph = eg.from_networkx(nx_input)
    lost = []
    for name, converted, nodes, edges in [
        ("to_networkx", nx_graph, dict(nx_graph.nodes(data=True)), list(nx_graph.edges(data=True))),
        ("from_networkx", eg_graph, dict(eg_graph.nodes), list(eg_graph.edges)),
    ]:
        assert converted.is_directed()
        assert set(nodes) == set(original.nodes)
        assert {(u, v) for u, v, _ in edges} == {("01", "1")}
        assert converted.graph == original.graph
        if nodes == original.nodes and edges == original.edges:
            continue
        assert all(attrs == {} for attrs in nodes.values()), (name, nodes)
        assert all(attrs == {} for _, _, attrs in edges), (name, edges)
        lost.append(name)
    if lost:
        return "Known attribute loss in " + ", ".join(lost) + ": node/edge attributes are empty; topology, isolates, direction and graph metadata survive."
    return None


INTEROP = [check_csv_node_inventory, check_graphml_roundtrip, check_gml_roundtrip,
           check_networkx_explicit_copy, check_hif_offline_roundtrip]
INTEROP_DIAGNOSTICS = [check_networkx_attribute_loss]
