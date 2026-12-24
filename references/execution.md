# Execution paths and scale

## Establish the imported build

Run the skill's `scripts/check_environment.py` using the same interpreter that will
execute the task. Inspect both `Python-EasyGraph` metadata and `easygraph.__file__`.
Editable installs and `PYTHONPATH` can select a different source tree from the
distribution metadata. Check a source checkout's commit and dirty state without
changing it. Prefer the metadata of the target official release over an old README. [EX-001](#ex-001)

The intended package is `Python-EasyGraph`. If it must be installed, use the
project's dependency workflow in a dedicated environment and pin the chosen
release. In a selected isolated environment the command is

```bash
python -m pip install 'Python-EasyGraph==1.6.3'
```

Do not reinstall or upgrade the user's active research environment merely to run
a small check. Do not assume an sdist checkout can import before its extension is
built. A `cpp_easygraph` directory can be found as a namespace package without
providing the compiled `Graph` class. Diagnose that import mismatch explicitly. [EX-002](#ex-002)

## Python, C++ and GPU are distinct contracts

| Path | Evidence required |
|---|---|
| Python `Graph` / `DiGraph` | Installed signature, task-specific fixture and result type |
| `G.cpp()` / compiled hybrid functions | Available compiled extension, actual target signature, return type, external-ID mapping and isolate handling |
| OpenMP / multiprocessing | The particular function's supported controls, thread/process configuration and measured correctness |
| EGGPU | Build configuration enabling the supported CUDA implementation, device/runtime compatibility, proof that the selected algorithm used that path |
| Hypergraph tensors on a device | Supported tensor operation and device placement. This does not establish a CUDA backend for ordinary graph functions |

Some functions dispatch via EasyGraph's `hybrid` decorator. Python function
introspection alone does not reveal the compiled function's full contract. The wrapper can catch an AttributeError and run the Python path.
A compiled graph alone cannot establish which implementation ran.
Do not assume identical keywords, defaults or output schemas. Validate isolated
nodes and ID mapping before treating C++ components as Python node sets. [EX-003](#ex-003)

Do not invent `backend="cugraph"`, `backend="gpu"`, `Graph.to("cuda")` or automatic
multi-node support. CUDA-enabled PyTorch, an NVIDIA GPU, or successful EasyGraph
import does not prove an EGGPU build. Follow the matching official build docs when
an accelerated build is actually needed. Surface any fallback. The sdist defaults to `EASYGRAPH_ENABLE_GPU=OFF`.
Verify build logs and dispatch for the specific function. [EX-004](#ex-004)

## Large graphs

The 1.6.3 Python PageRank implementation allocates dense arrays and uses
eigendecomposition. One float64 `n × n` matrix alone consumes approximately
`8 * n * n` bytes, before workspaces and copies. At one million vertices this is
about 8 TB, so that implementation is not a feasible default for a million-node
request. First establish a supported sparse/accelerated implementation with the
same semantics, or explain the required implementation change. [EX-005](#ex-005)

Measure only after correctness. Record ingestion, construction, ID mapping,
conversion/transfer, algorithm and output costs. For asynchronous GPU work use
the backend's synchronization mechanism around measured regions. Record hardware,
build, version, graph size, warm-up and repeat policy. Compare equivalent algorithms
and parameters. The bundled CPU fixture provides no measured speedup or scalability
evidence.

## Probe one API without a workload

From the skill root, use `python scripts/inspect_api.py Graph.degree` for a
signature, or `python scripts/inspect_api.py pagerank --probe` for a tiny call.
Only predeclared fixtures execute. Inspecting a callable by name does not load
user expressions or run arbitrary algorithms. In particular, the effective-size
probe shows **actual** library output. Read [structural holes](structural-holes.md)
before using it. The environment report separates distribution metadata,
actual source path, a loaded compiled module and evidence of dispatch.

## Component identity on the compiled build

In a separate process with the recorded Linux wheel, a Python graph with
string IDs z, a, solo and solo2 and one edge z–a produced three components.
The compiled `G.cpp()` object retained the four vertices. Calling
`eg.connected_components` on it returned a dictionary with one numeric group
and two internal integers. Iterating the dictionary would expose only its keys.
Inspect the actual mapping and compare the full external-ID partition, including
singletons. If no reliable mapping is available, retain the Python result
for the requested analysis where allowed and report the compiled limitation.
This one case establishes neither parity nor speed for any other function. [EX-006](#ex-006)

## Reproducible timing

Freeze a graph and parameters. Test equivalent output first, then warm up
both implementations. For a small comparison use at least five repetitions,
report median and spread, and keep conversion in the end-to-end measurement.
If a representation is reused, report one query and the expected batch size
separately. Control BLAS and OpenMP thread counts and distinguish `n_workers`
processes from native threads. Include ID remapping, synchronization, and
materialization of lazy outputs. Test any claimed reuse by counting executions
on repeated sources. Run a small representative workload before a full batch.
Report regressions as well as improvements. Avoid a performance recommendation
when timings are dominated by warm-up or variability. [EX-007](#ex-007)

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### EX-001

Recommendation · [Python-EasyGraph 1.6.3 1.6.3, Download files](https://pypi.org/project/Python-EasyGraph/1.6.3/) · `__init__.py:L1-L18` · Check `runtime:environment`

### EX-002

Limitation · `classes/graph.py:L1553-L1578`

### EX-003

API · `utils/decorators.py:hybrid L144–159` · `classes/graph.py:Graph.cpp L1553–1561`

### EX-004

Limitation · `@sdist/CMakeLists.txt:L5-L19` · `utils/decorators.py:hybrid L144–159`

### EX-005

API · `functions/centrality/pagerank.py:google_matrix L42–58` · `functions/centrality/pagerank.py:pagerank L9–39` · Check `check_pagerank`, `runtime:compiled`

### EX-006

Deviation · `functions/components/connected.py:connected_components L58–81` · `classes/graph.py:Graph.cpp L1553–1561` · `@sdist/cpp_easygraph/functions/components/connected.cpp:L43-L100` · Check `runtime:compiled`

### EX-007

Recommendation · `utils/decorators.py:hybrid L144–159` · `classes/graph.py:Graph.cpp L1553–1561`
