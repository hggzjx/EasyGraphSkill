#!/usr/bin/env python3
"""Inspect a public EasyGraph symbol. Execute only named, bounded CPU fixtures."""

import argparse
import contextlib
import importlib.metadata
import inspect
import io
import json
import re
import sys


def describe(obj):
    info = {"callable": callable(obj)}
    if callable(obj):
        try:
            info["signature"] = str(inspect.signature(obj))
        except (TypeError, ValueError):
            info["signature"] = None
        try:
            info["source"] = inspect.getsourcefile(inspect.unwrap(obj))
        except (TypeError, ValueError):
            info["source"] = None
    return info


def probes(eg, evidence):
    # Construct fresh graphs for every probe. Never evaluate a user expression.
    def path():
        g = eg.Graph()
        g.add_nodes(["z", "mid", "a"])
        g.add_edges_from([("z", "mid"), ("mid", "a")])
        evidence["node_index"] = dict(g.node_index)
        return g

    def line():
        h = eg.Hypergraph(num_v=5, e_list=[[0, 1, 2], [1, 2, 3], [3, 4]], merge_op="sum")
        evidence.update(fixture="overlap threshold 2, weight=False", columns=h.e[0])
        return h.get_linegraph(s=2, weight=False)

    def cycle():
        evidence["fixture"] = "x <-> y"
        g = eg.DiGraph()
        g.add_edges_from([("x", "y"), ("y", "x")])
        return g

    return {
        "pagerank": lambda: eg.pagerank(cycle(), weight=None),
        "single_source_dijkstra": lambda: eg.single_source_dijkstra(path(), "z"),
        "single_source_bfs": lambda: eg.single_source_bfs(path(), "z"),
        "connected_components": lambda: eg.connected_components(path()),
        "louvain_communities": lambda: eg.louvain_communities(path()),
        "betweenness_centrality": lambda: eg.betweenness_centrality(path(), normalized=False),
        "closeness_centrality": lambda: eg.closeness_centrality(path()),
        "k_core": lambda: eg.k_core(path()),
        "constraint": lambda: eg.constraint(path(), weight=None),
        "effective_size": lambda: eg.effective_size(path(), weight=None),
        "clustering": lambda: eg.clustering(path()),
        "Hypergraph.get_linegraph": line,
    }


def json_value(value):
    if isinstance(value, set):
        return sorted(value)
    if hasattr(value, "tolist"):
        return value.tolist()
    if hasattr(value, "item"):
        return value.item()
    raise TypeError(f"Unsupported result type {type(value).__name__}")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, epilog="Available probes: " + ", ".join(sorted(probes(None, {}))))
    parser.add_argument("api", help="Public name, e.g. pagerank or Graph.degree")
    parser.add_argument("--probe", action="store_true", help="Run a built-in tiny fixture if defined")
    args = parser.parse_args()
    name = re.sub(r"^(easygraph|eg)\.", "", args.api)
    report = {"api": name, "status": "error", "executed": False}
    capture = io.StringIO()
    try:
        with contextlib.redirect_stdout(capture), contextlib.redirect_stderr(capture):
            import easygraph as eg
            report["module_file"] = eg.__file__
            try:
                report["distribution_version"] = importlib.metadata.version("Python-EasyGraph")
            except importlib.metadata.PackageNotFoundError:
                report["distribution_version"] = None
            if not re.fullmatch(r"[A-Za-z]\w*(\.[A-Za-z]\w*)*", name):
                raise ValueError("Use a public dotted name without arguments")
            obj = eg
            for part in name.split("."):
                obj = inspect.getattr_static(obj, part)
            report.update(describe(obj))
            if not callable(obj):
                raise TypeError("The supplied name does not resolve to a public callable")
            report["return_evidence"] = "signature only"
            if args.probe:
                fixtures = probes(eg, report)
                chosen = fixtures.get(name)
                if chosen is None:
                    raise ValueError("No fixture for this name. Available: " + ", ".join(sorted(fixtures)))
                report["fixture"] = "z -- mid -- a"
                value = chosen()
                report.update(executed=True, return_type=type(value).__name__,
                              return_evidence="observed on a tiny Python graph, no correctness certification")
                if inspect.isgenerator(value):
                    value = list(value)
                if name == "Hypergraph.get_linegraph":
                    value = {"nodes": list(value.nodes), "edges": list(value.edges)}
                    report["caution"] = "Read references/hypergraphs.md before using weighted projections."
                report["sample"] = value
                if name in {"k_core", "betweenness_centrality", "closeness_centrality"}:
                    index = report["node_index"]
                    report["order"] = sorted(index, key=index.get)
                if name == "effective_size":
                    report["caution"] = "Check the unweighted star deviation in references/structural-holes.md."
            report["status"] = "ok"
    except Exception as exc:
        report["error"] = {"type": type(exc).__name__, "message": str(exc)}
    report["messages"] = capture.getvalue().strip()
    try:
        print(json.dumps(report, indent=2, default=json_value, allow_nan=False))
    except (ValueError, TypeError) as exc:
        print(json.dumps({"api": name, "status": "error", "executed": report["executed"],
                          "error": {"type": type(exc).__name__, "message": str(exc)}}))
        return 1
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
