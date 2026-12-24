#!/usr/bin/env python3
"""Inspect the loaded package and Python signatures. No installations or graph jobs."""
import contextlib
import importlib.metadata
import importlib.machinery
import io
import json
from pathlib import Path
import platform
import sys

from inspect_api import describe


def package_version(name):
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return None


def main():
    report = {
        "python": sys.version.split()[0], "executable": sys.executable,
        "platform": platform.platform(), "status": "error",
        "packages": {name: package_version(name) for name in
                     ("Python-EasyGraph", "numpy", "scipy", "torch", "networkx", "matplotlib", "gensim")},
        "warnings": [],
    }
    captured = io.StringIO()
    try:
        with contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
            import easygraph as eg

            actual = Path(eg.__file__).resolve()
            report["module_file"] = str(actual)
            if report["packages"]["Python-EasyGraph"]:
                dist = importlib.metadata.distribution("Python-EasyGraph")
                expected = Path(dist.locate_file("easygraph/__init__.py")).resolve()
                report["distribution_module"] = str(expected)
                if actual != expected:
                    report["warnings"].append("Check an editable install, source checkout or import shadowing.")
            else:
                report["warnings"].append("No distribution metadata. Identify the loaded checkout separately.")
            if report["packages"]["Python-EasyGraph"] != "1.6.3":
                report["warnings"].append("Different or unknown build. Recheck version-specific recipes.")
            report["apis"] = {name: describe(vars(eg).get(name)) for name in (
                "Graph", "DiGraph", "Hypergraph", "pagerank", "single_source_dijkstra",
                "betweenness_centrality", "closeness_centrality", "connected_components",
                "weakly_connected_components", "strongly_connected_components",
                "louvain_communities", "to_scipy_sparse_array", "constraint", "effective_size",
                "get_structural_holes_HIS", "get_structural_holes_MaxD", "s_betweenness",
                "k_core", "to_networkx", "read_graphml")}
            cpp = sys.modules.get("cpp_easygraph")
            path = getattr(cpp, "__file__", None)
            report["compiled"] = {
                "loaded_file": path,
                "native_extension_loaded": bool(path and path.endswith(tuple(importlib.machinery.EXTENSION_SUFFIXES))),
                "graph_callable": callable(getattr(cpp, "Graph", None)),
                "eg_gpu_dispatch": "unverified",
            }
            if not all(report["apis"][n]["callable"] for n in ("Graph", "DiGraph")):
                raise ImportError("Loaded easygraph lacks Graph or DiGraph. Check import path and distribution.")
            report["status"] = "ok"
    except Exception as exc:
        report["error"] = {"type": type(exc).__name__, "message": str(exc)}
    report["import_messages"] = captured.getvalue().strip()
    report["scope"] = "Import and signatures only. Use inspect_api.py --probe for a bounded CPU call."
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    raise SystemExit(main())
