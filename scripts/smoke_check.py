#!/usr/bin/env python3
"""Check small graph contracts against analytic answers; no downloads or benchmarks."""

import argparse
import contextlib
import importlib.metadata
import io
import json
import math
import sys


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def close(actual, expected, label):
    require(math.isfinite(float(actual)), f"{label}: non-finite {actual}")
    require(math.isclose(float(actual), expected, rel_tol=1e-7, abs_tol=1e-9),
            f"{label}: {actual} != {expected}")


def centrality_by_node(graph, values):
    if isinstance(values, dict):
        require(set(values) == set(graph.nodes), "centrality node set differs")
        return values
    require(len(values) == len(graph.nodes), "centrality length differs")
    return {node: values[index] for node, index in graph.node_index.items()}


def check_components(eg):
    graph = eg.Graph()
    graph.add_nodes(["z", "a", "m", "isolated"])
    graph.add_edges_from([("z", "a"), ("a", "m")])
    actual = {frozenset(c) for c in eg.connected_components(graph)}
    require(actual == {frozenset(["z", "a", "m"]), frozenset(["isolated"])},
            f"component membership: {actual}")
    require(isinstance(graph.nodes, dict), "nodes is not a dictionary")
    require(all(len(e) == 3 for e in graph.edges), "edges must include attributes")


def check_paths(eg):
    graph = eg.DiGraph()
    graph.add_nodes(["source", "via", "target", "unreachable"])
    graph.add_weighted_edges_from([
        ("source", "via", 2), ("via", "target", 3), ("source", "target", 9)
    ], weight="cost")
    result = eg.single_source_dijkstra(graph, "source", weight="cost")
    require(result == {"source": 0, "via": 2, "target": 5}, f"distance mapping: {result}")
    require(eg.single_source_bfs(graph, "source")["target"] == 1, "BFS distance")


def check_centrality(eg):
    graph = eg.Graph()
    graph.add_nodes(["endpoint-z", "middle", "endpoint-a"])
    graph.add_edges_from([("endpoint-z", "middle"), ("middle", "endpoint-a")])
    between = centrality_by_node(graph, eg.betweenness_centrality(
        graph, weight=None, normalized=False))
    proximity = centrality_by_node(graph, eg.closeness_centrality(graph, weight=None))
    for node in graph.nodes:
        close(between[node], 1 if node == "middle" else 0, f"betweenness {node}")
        close(proximity[node], 1 if node == "middle" else 2 / 3, f"closeness {node}")


def check_pagerank(eg):
    graph = eg.DiGraph()
    graph.add_nodes(["z", "a", "m", "isolated"])
    graph.add_edges_from([("z", "a"), ("a", "m"), ("m", "z")])
    alpha = 0.85
    result = eg.pagerank(graph, alpha=alpha, weight=None)
    require(isinstance(result, dict) and set(result) == set(graph.nodes), "PageRank IDs")
    isolated = (1 - alpha) / (4 - alpha)
    for node, score in result.items():
        close(score, isolated if node == "isolated" else (1 - isolated) / 3,
              f"PageRank {node}")
    close(sum(result.values()), 1, "PageRank sum")


def check_weighted_pagerank(eg):
    graph = eg.DiGraph()
    graph.add_weighted_edges_from([("hub", "heavy", 2), ("hub", "light", 1),
                                   ("heavy", "hub", 1), ("light", "hub", 1)])
    result = eg.pagerank(graph, alpha=0.85, weight="weight")
    # Hand-derived stationary equations: h=.05+.85*(1-h).
    hub = 0.90 / 1.85
    expected = {"hub": hub, "heavy": 0.05 + 0.85 * hub * 2 / 3,
                "light": 0.05 + 0.85 * hub / 3}
    require(set(result) == set(expected), "weighted PageRank IDs")
    for node in expected:
        close(result[node], expected[node], f"weighted PageRank {node}")


def check_subgraph_matrix(eg):
    graph = eg.Graph()
    graph.add_nodes(["outside", "z", "a", "isolated"])
    graph.add_weighted_edges_from([("outside", "z", 9), ("z", "a", 2)])
    selected = ["isolated", "a", "z"]
    subgraph = graph.nodes_subgraph(from_nodes=selected)
    require(set(subgraph.nodes) == set(selected), "induced subgraph nodes")
    # Full nodelist of the induced graph avoids the strict-subset conversion path.
    matrix = eg.to_scipy_sparse_array(subgraph, nodelist=selected, weight="weight")
    require(matrix.toarray().tolist() == [[0, 0, 0], [0, 0, 2], [0, 2, 0]],
            "matrix order, isolates or weights differ")


def check_hypergraph(eg):
    constructor = vars(eg).get("Hypergraph")
    require(callable(constructor), "Hypergraph unavailable; inspect the PyTorch dependency")
    graph = constructor(num_v=5, e_list=[[0, 1, 2], [2, 3]], merge_op="sum")
    require(graph.num_v == 5 and graph.num_e == 2, "hypergraph size")
    require(len(graph.e) == 3, "hyperedge tuple contract changed")
    require({frozenset(e) for e in graph.e[0]} == {frozenset([0, 1, 2]), frozenset([2, 3])},
            "hyperedge membership")
    matrix = graph.incidence_matrix
    require(matrix.shape == (5, 2), "incidence matrix shape")
    require(matrix.toarray().tolist() == [[1, 0], [1, 0], [1, 1], [0, 1], [0, 0]],
            "incidence values or isolated vertex differ")


def check_sparse_weight_normalization(eg):
    graph = eg.DiGraph()
    graph.add_nodes(["outside", "z", "a", "isolated"])
    graph.add_edge("z", "a", cost=3, weight=99)
    graph.add_edge("outside", "z", cost=7)
    order = ["isolated", "a", "z"]
    for key, expected in [("cost", 3), (None, 1)]:
        subgraph = graph.nodes_subgraph(from_nodes=order)
        normalized = eg.DiGraph() if subgraph.is_directed() else eg.Graph()
        normalized.add_nodes(order)
        for u, v, attributes in subgraph.edges:
            normalized.add_edge(u, v, weight=1 if key is None else attributes.get(key, 1))
        matrix = eg.to_scipy_sparse_array(normalized, nodelist=order, weight="weight")
        require(matrix.toarray().tolist() == [[0, 0, 0], [0, 0, 0], [0, expected, 0]],
                f"sparse normalization failed for {key}")
    require(graph["z"]["a"]["weight"] == 99, "input graph was modified")


def check_degree_modes(eg):
    graph = eg.Graph()
    graph.add_node("solo")
    graph.add_edge("a", "b", weight=7)
    for key, expected in [(None, 1), ("weight", 7)]:
        values = graph.copy().degree(weight=key)
        require(values == {"a": expected, "b": expected, "solo": 0}, str(values))


def diagnose_degree_cache(eg):
    graph = eg.Graph()
    graph.add_edge("a", "b", weight=7)
    require(graph.degree(weight=None) == {"a": 1, "b": 1}, "unweighted")
    result = graph.degree(weight="weight")
    if result == {"a": 7, "b": 7}:
        return None
    require(result == {"a": 1, "b": 1}, str(result))
    return "Repeating degree with a different weight reuses the first cached result."


def check_weak_strong(eg):
    graph = eg.DiGraph()
    graph.add_node("solo")
    graph.add_edges_from([("a", "b"), ("b", "a"), ("b", "c")])
    for fn, expected in [(eg.weakly_connected_components, [{"solo"}, {"a", "b", "c"}]),
                         (eg.strongly_connected_components, [{"solo"}, {"a", "b"}, {"c"}])]:
        groups = list(fn(graph))
        require(len(groups) == len(expected) and set(map(frozenset, groups)) ==
                set(map(frozenset, expected)), str(groups))


def check_karate_bfs(eg):
    from collections import deque
    graph = eg.get_graph_karateclub()
    require((len(graph.nodes), len(graph.edges)) == (34, 78), "unexpected Karate topology")
    adjacent = {v: set() for v in graph.nodes}
    for v, w, _ in graph.edges:
        adjacent[v].add(w)
        adjacent[w].add(v)
    for start in graph.nodes:
        distance = {start: 0}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v in adjacent[u] - distance.keys():
                distance[v] = distance[u] + 1
                queue.append(v)
        require(eg.single_source_bfs(graph, start) == distance, f"BFS from {start}")


def check_directed_closeness(eg):
    for edges, first, last in [([("p", "q"), ("q", "r")], "p", "r"),
                               ([("q", "p"), ("r", "q")], "r", "p")]:
        graph = eg.DiGraph()
        graph.add_nodes(["r", "p", "q", "isolated"])
        graph.add_edges_from(edges)
        scores = centrality_by_node(graph, eg.closeness_centrality(graph, weight=None))
        for node, expected in [(first, 4 / 9), ("q", 1 / 3), (last, 0), ("isolated", 0)]:
            close(scores[node], expected, node)


def check_triangle_and_core(eg):
    graph = eg.Graph()
    graph.add_nodes(["b", "a", "isolated", "c", "tail"])
    graph.add_edges_from([("a", "b"), ("b", "c"), ("c", "a"), ("c", "tail")])
    scores = eg.clustering(graph, weight=None)
    core = centrality_by_node(graph, eg.k_core(graph))
    for node, expected in {"b": 1, "a": 1, "c": 1 / 3, "tail": 0, "isolated": 0}.items():
        close(scores[node], expected, node)
    require(core == {"a": 2, "b": 2, "c": 2, "tail": 1, "isolated": 0}, str(core))


def check_empty_graph(eg):
    graph = eg.Graph()
    require(eg.pagerank(graph) == {}, "expected empty rank mapping")
    require(list(eg.connected_components(graph)) == [], "expected no components")


def main():
    import collections
    import domain_checks as domain
    import interop_checks as io_checks
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("hypergraph", "social", "interop", "all"):
        parser.add_argument("--" + option, action="store_true", help="Include " + option + " checks")
    args = parser.parse_args()
    report = {"python": sys.version.split()[0], "tests": [], "status": "error"}
    captured = io.StringIO()
    try:
        if not __debug__:
            raise RuntimeError("Rerun without -O or PYTHONOPTIMIZE to enable assertion checks")
        with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
            import easygraph as eg

            version = importlib.metadata.version("Python-EasyGraph")
            report.update(easygraph_version=version, module_file=eg.__file__)
            checks = [check_components, check_paths, check_centrality, check_pagerank,
                      check_weighted_pagerank, check_subgraph_matrix, check_sparse_weight_normalization,
                      check_degree_modes, check_weak_strong, check_karate_bfs,
                      check_directed_closeness, check_triangle_and_core, check_empty_graph]
            diagnostics = [diagnose_degree_cache]
            if args.hypergraph or args.all:
                checks += [check_hypergraph] + domain.HYPERGRAPH
                diagnostics += domain.HYPERGRAPH_DIAGNOSTICS
            if args.social or args.all:
                checks += domain.SOCIAL
                diagnostics += domain.SOCIAL_DIAGNOSTICS
            if args.interop or args.all:
                checks += io_checks.INTEROP
                diagnostics += io_checks.INTEROP_DIAGNOSTICS
            for check in checks + diagnostics:
                row = {"name": check.__name__, "status": "pass",
                       "kind": "diagnostic" if check in diagnostics else "contract"}
                try:
                    note = check(eg)
                    if note:
                        require(check in diagnostics and version == "1.6.3", note)
                        row.update(status="known_deviation", detail=note)
                except ModuleNotFoundError as exc:
                    row.update(status="skip" if exc.name in {"networkx", "torch", "lxml"} else "fail",
                               error=str(exc))
                except Exception as exc:
                    row.update(status="fail", error=f"{type(exc).__name__}: {exc}")
                report["tests"].append(row)
            counts = collections.Counter(t["status"] for t in report["tests"])
            report["counts"] = dict(counts)
            report["status"] = "fail" if counts["fail"] else "incomplete" if counts["skip"] else "pass"
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    report["messages"] = captured.getvalue().strip()
    report["scope"] = "Tiny offline CPU contracts. Read known deviations separately. No GPU or speed claims."
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
