"""Small CPU domain contracts and narrowly identified 1.6.3 deviations.

No downloads or performance claims. Diagnostic functions return a description only
for an exact observed deviation on 1.6.3; unexpected results fail normally.
"""

import importlib.metadata
import math


def _close(actual, expected):
    assert math.isfinite(float(actual)), actual
    assert math.isclose(float(actual), expected, rel_tol=1e-7, abs_tol=1e-9), (actual, expected)


def _partition(parts, nodes):
    parts = [set(c) for c in parts]
    assert all(parts), parts
    assert sum(map(len, parts)) == len(set().union(*parts)), parts
    assert set().union(*parts) == set(nodes), parts
    return {frozenset(c) for c in parts}


def _edges(graph):
    return {frozenset((u, v)) for u, v, _ in graph.edges}


def _scores(graph, values):
    if isinstance(values, dict):
        assert set(values) == set(graph.nodes)
        return values
    assert len(values) == len(graph.nodes)
    return {node: values[index] for node, index in graph.node_index.items()}


def _known(message):
    assert importlib.metadata.version("Python-EasyGraph") == "1.6.3", message
    return message


def _star(eg, weighted=False):
    graph = eg.Graph()
    graph.add_nodes(["hub", "left", "right", "last"])
    for leaf in ["left", "right", "last"]:
        graph.add_edge("hub", leaf, **({"strength": 1.0} if weighted else {}))
    return graph


def _bridge(eg):
    graph = eg.Graph()
    graph.add_edges_from([("a", "b"), ("b", "c"), ("c", "a"),
                          ("d", "e"), ("e", "f"), ("f", "d"), ("c", "d")])
    return graph, [frozenset("abc"), frozenset("def")]


def _cycle(eg, key):
    graph = eg.Graph()
    graph.add_weighted_edges_from([("a", "b", 1), ("b", "c", 10),
                                   ("c", "d", 1), ("d", "a", 10)], weight=key)
    return graph


def _hypergraph(eg):
    return eg.Hypergraph(num_v=5, e_list=[[0, 1, 2], [1, 2, 3], [3, 4]], merge_op="sum")


def _modularity(graph, parts, key):
    """Independent simple undirected, loop-free modularity definition."""
    nodes = set(graph.nodes)
    _partition(parts, nodes)
    degree = dict.fromkeys(nodes, 0.0)
    edges = []
    for u, v, data in graph.edges:
        assert u != v and not graph.is_directed()
        value = 1.0 if key is None else data.get(key, 1.0)
        assert math.isfinite(value) and value > 0
        degree[u] += value
        degree[v] += value
        edges.append((u, v, value))
    mass = sum(w for _, _, w in edges)
    assert mass > 0
    return sum(sum(w for u, v, w in edges if u in c and v in c) / mass
               - (sum(degree[u] for u in c) / (2 * mass)) ** 2 for c in parts)


def check_constraint_star(eg):
    graph = _star(eg)
    graph.add_node("isolated")
    result = eg.constraint(graph, weight=None)
    assert set(result) == set(graph.nodes)
    _close(result["hub"], 1 / 3)
    for leaf in ["left", "right", "last"]:
        _close(result[leaf], 1)
    assert math.isnan(result["isolated"])


def check_triangle_structural_metrics(eg):
    graph = eg.Graph()
    graph.add_edges_from([("z", "a"), ("a", "m"), ("m", "z")])
    size = eg.effective_size(graph, weight=None)
    constraint = eg.constraint(graph, weight=None)
    assert set(size) == set(constraint) == set(graph.nodes)
    for node in graph.nodes:
        _close(size[node], 1)
        _close(constraint[node], 9 / 8)


def check_effective_size_unit_weight_route(eg):
    graph = _star(eg, weighted=True)
    values = eg.effective_size(graph, weight="strength")
    assert set(values) == set(graph.nodes)
    _close(values["hub"], 3)
    for leaf in ["left", "right", "last"]:
        _close(values[leaf], 1)
    _close(eg.efficiency(_star(eg, weighted=True), weight="strength")["hub"], 1)


def check_his_two_communities(eg):
    graph, communities = _bridge(eg)
    subsets, influence, spans = eg.get_structural_holes_HIS(graph, communities, epsilon=1e-6)
    assert subsets == [(0, 1)]
    assert set(influence) == set(spans) == set(graph.nodes)
    # Fixed-point equations on this symmetric fixture give bridge H=1.2,
    # peripheral H=.66; the API returns the previous iterate at convergence.
    for node in graph.nodes:
        assert set(influence[node]) == {0, 1} and set(spans[node]) == {0}
        expected = 1.2 if node in {"c", "d"} else .66
        assert abs(spans[node][0] - expected) < 1e-5, spans
        assert all(math.isfinite(x) and x >= 0 for x in influence[node].values())


def check_maxd_bridge_ids(eg):
    graph, communities = _bridge(eg)
    selected = eg.get_structural_holes_MaxD(graph, 1, communities)
    assert len(selected) == len(set(selected)) == 1
    assert set(selected) <= {"c", "d"}, selected
    assert set(selected) <= set(graph.nodes)
    # Both bridge endpoints are symmetry-equivalent; do not assert a tie order.


def check_modularity_analytic(eg):
    graph, communities = _bridge(eg)
    expected = 5 / 14  # 2 * (3/7 - (7/14)**2).
    _close(_modularity(graph, communities, None), expected)
    _close(eg.modularity(graph, communities, weight=None), expected)


def check_louvain_node_coverage(eg):
    graph, _ = _bridge(eg)
    graph.add_node("isolated")
    actual = _partition(eg.louvain_communities(graph, weight="weight"), graph.nodes)
    assert actual == {frozenset("abc"), frozenset("def"), frozenset(["isolated"])}
    empty = eg.Graph()
    empty.add_nodes(["z", "a"])
    assert _partition(eg.louvain_communities(empty), empty.nodes) == {frozenset(["z"]), frozenset(["a"])}


def check_louvain_normalized_weights(eg):
    original = _cycle(eg, "strength")
    graph = eg.Graph()
    graph.add_nodes(list(original.nodes))
    for u, v, data in original.edges:
        graph.add_edge(u, v, weight=data["strength"])
    parts = eg.louvain_communities(graph, weight="weight")
    assert _partition(parts, graph.nodes) == {frozenset("ad"), frozenset("bc")}
    _close(_modularity(original, parts, "strength"), 9 / 22)
    assert all("weight" not in data for _, _, data in original.edges)


def check_hypergraph_merge_sum(eg):
    graph = eg.Hypergraph(num_v=4, e_list=[[0, 1], [1, 0], [1, 2]],
                         e_weight=[2, 3, 7], merge_op="sum")
    edges, weights, properties = graph.e
    assert graph.num_e == 2 and len(properties) == 2
    actual = {frozenset(edge): value for edge, value in zip(edges, weights)}
    assert actual == {frozenset([0, 1]): 5, frozenset([1, 2]): 7}


def check_hypergraph_external_ids(eg):
    labels = ["z", "a", "m", "isolated"]
    to_index = {node: index for index, node in enumerate(labels)}
    input_edges = [["z", "m"], ["a", "m"]]
    graph = eg.Hypergraph(num_v=len(labels), e_list=[[to_index[n] for n in e] for e in input_edges])
    incidence = graph.incidence_matrix.toarray()
    assert incidence.shape == (4, 2) and incidence[to_index["isolated"]].sum() == 0
    columns = [frozenset(labels[i] for i in edge) for edge in graph.e[0]]
    assert set(columns) == {frozenset(e) for e in input_edges}
    for j, edge in enumerate(columns):
        assert {labels[i] for i in range(4) if incidence[i, j] == 1} == set(edge)


def check_hypergraph_line_threshold(eg):
    graph = _hypergraph(eg)
    line = graph.get_linegraph(s=2, weight=False)
    assert set(line.nodes) == {0, 1, 2}
    assert _edges(line) == {frozenset([0, 1])}
    assert _partition(eg.connected_components(line), line.nodes) == {frozenset([0, 1]), frozenset([2])}


def check_hypergraph_clique_threshold(eg):
    # Fresh objects avoid cache reuse across projection parameters.
    graph = _hypergraph(eg).get_clique_expansion(s=2, weight=False)
    assert set(graph.nodes) == set(range(5))
    assert _edges(graph) == {frozenset([1, 2])}
    assert _partition(eg.connected_components(graph), graph.nodes) == {
        frozenset([1, 2]), frozenset([0]), frozenset([3]), frozenset([4])}


def check_hyperedge_centrality_mapping(eg):
    graph = _hypergraph(eg)
    line = graph.get_linegraph(s=1, weight=False)
    between = _scores(line, eg.s_betweenness(graph, s=1, weight=False))
    closeness = _scores(line, eg.s_closeness(graph, s=1, weight=False))
    assert len(graph.e[0]) == len(between) == 3
    for edge_id in line.nodes:
        _close(between[edge_id], 1 if edge_id == 1 else 0)
        _close(closeness[edge_id], 1 if edge_id == 1 else 2 / 3)
    assert frozenset(graph.e[0][1]) == frozenset([1, 2, 3])


def diagnose_effective_size_star(eg):
    result = eg.effective_size(_star(eg), weight=None)
    assert set(result) == {"hub", "left", "right", "last"}
    for leaf in ["left", "right", "last"]:
        _close(result[leaf], 1)
    if math.isclose(result["hub"], 3):
        return None
    _close(result["hub"], 1)
    return _known("Unweighted effective_size gives 1 for the three-leaf star center; Borgatti's formula gives 3.")


def diagnose_louvain_strength(eg):
    graph = _cycle(eg, "strength")
    parts = eg.louvain_communities(graph, weight="strength")
    actual = _partition(parts, graph.nodes)
    if actual == {frozenset("ad"), frozenset("bc")}:
        _close(_modularity(graph, parts, "strength"), 9 / 22)
        return None
    assert actual == {frozenset("ab"), frozenset("cd")}, actual
    _close(_modularity(graph, parts, "strength"), -9 / 22)
    return _known("Louvain ignores the custom strength weights on the four-cycle fixture; weighted modularity is -9/22 instead of 9/22.")


def diagnose_hypergraph_weighted_s2(eg):
    line = _hypergraph(eg).get_linegraph(s=2, weight=True)
    assert set(line.nodes) == {0, 1, 2}
    actual = {frozenset([u, v]): d["weight"] for u, v, d in line.edges}
    if actual == {frozenset([0, 1]): 2}:
        return None
    observed = {frozenset([0, 1]): 2, frozenset([1, 2]): 1,
                frozenset([0]): 0, frozenset([1]): 0, frozenset([2]): 0}
    assert actual == observed, actual
    return _known("Weighted s=2 line graph retains an overlap-1 edge and three zero-weight self-loops; the threshold is not applied.")


def diagnose_hypergraph_edge_components_s2(eg):
    parts = _partition(_hypergraph(eg).s_connected_components(s=2, edges=True, return_singletons=True), range(3))
    if parts == {frozenset([0, 1]), frozenset([2])}:
        return None
    assert parts == {frozenset([0, 1, 2])}, parts
    return _known("s_connected_components(s=2, edges=True) merges an overlap-1 hyperedge into the component.")


def diagnose_hypergraph_node_components_s2(eg):
    parts = _partition(_hypergraph(eg).s_connected_components(s=2, edges=False, return_singletons=True), range(5))
    expected = {frozenset([1, 2]), frozenset([0]), frozenset([3]), frozenset([4])}
    if parts == expected:
        return None
    assert parts == {frozenset(range(5))}, parts
    return _known("s_connected_components(s=2, edges=False) does not forward the node overlap threshold.")


SOCIAL = [check_constraint_star, check_triangle_structural_metrics,
          check_effective_size_unit_weight_route, check_his_two_communities,
          check_maxd_bridge_ids, check_modularity_analytic,
          check_louvain_node_coverage, check_louvain_normalized_weights]
HYPERGRAPH = [check_hypergraph_merge_sum, check_hypergraph_external_ids,
              check_hypergraph_line_threshold, check_hypergraph_clique_threshold,
              check_hyperedge_centrality_mapping]
SOCIAL_DIAGNOSTICS = [diagnose_effective_size_star, diagnose_louvain_strength]
HYPERGRAPH_DIAGNOSTICS = [diagnose_hypergraph_weighted_s2,
                        diagnose_hypergraph_edge_components_s2,
                        diagnose_hypergraph_node_components_s2]
