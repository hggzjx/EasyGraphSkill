# Troubleshooting by observed failure

Capture the actual exception, interpreter, distribution version, import location
and smallest reproducer before changing dependencies or algorithms. A source tree
in the working directory can override `PYTHONPATH` during `python -c`/stdin runs.
Run probes outside the checkout and verify `easygraph.__file__`. [TS-001](#ts-001)

```python
import importlib.metadata
import inspect
import easygraph as eg

version = importlib.metadata.version("Python-EasyGraph")
print(version, eg.__file__)
print(inspect.signature(eg.pagerank))
assert callable(eg.Graph) and callable(eg.pagerank)
```

| Symptom | Likely cause in the inspected/tested 1.6.3 path | Concrete next action |
|---|---|---|
| `ModuleNotFoundError: easygraph` | Wrong interpreter or package absent | Run `scripts/check_environment.py` with the project's interpreter. Distribution is `Python-EasyGraph`. |
| `cpp_easygraph` found but no `Graph` | Unbuilt checkout or namespace directory shadows extension | Inspect both module paths and the build, then use the matching wheel or complete the requested source build. |
| `eg.__version__` missing/unreliable | Version is not established by that attribute | Use distribution metadata plus import path. Record checkout commit if applicable. |
| `Graph` has no `subgraph` | NetworkX method assumed | Use `nodes_subgraph(from_nodes=...)`. Validate requested nodes exist. [TS-002](#ts-002) |
| Sparse conversion fails only for subset nodes | Converter calls missing `subgraph` internally | Induce a graph first and pass its complete ordered node list. [TS-003](#ts-003) |
| Sparse matrix ignores `weight=None` or custom key | Converter reads literal `weight` | Normalize into a separate graph as in [graph analysis](graph-analysis.md). [TS-004](#ts-004) |
| Centrality list indexed by string raises error | Return is a sequence | Map through the same graph's `node_index`. Do not sort labels independently. [TS-005](#ts-005) |
| Closeness with `sources` subset fails | All-node output assembly accesses missing scores | Use a verified full-vector/filter path if feasible. Otherwise inspect a supported equivalent. [TS-006](#ts-006) |
| Weighted degree repeats unweighted result | Undirected degree cache ignores weight argument | Compute variants on separate fresh copies. [TS-007](#ts-007) |
| Weights/features disappear after conversion | NetworkX bridges drop node/edge attributes | Use the explicit copy in [data interchange](data-interop.md), then assert attributes. [TS-008](#ts-008) |
| PyG/DGL grouping cannot find a feature | Feature was lost in the bridge, or schema inconsistent | Build explicit mapped tensors and preserve isolates. Do not merely rename the feature. [TS-009](#ts-009) |
| `Hypergraph(num_v, edges)` misbehaves | Second argument is vertex properties | Pass `e_list=edges`. [TS-010](#ts-010) |
| Unpacking `H.e` into two values fails | Actual return has three items | Unpack edges, weights, properties. [TS-011](#ts-011) |
| HIF export pauses or prints validation warning | Export attempts a schema HTTP fetch | Use a pinned local schema for explicit validation. See the narrowly scoped offline fixture. [TS-012](#ts-012) |
| HIF export ignores a topology change | Stored `custom_hif_*` data can override regenerated fields | Reconcile original IDs/incidences with edited topology. Do not assume round-trip caches update themselves. [TS-013](#ts-013) |
| `from easygraph.model import HGNN` fails although torch imports | Optional aggregate imports can stop before defining HGNN | Try the inspected concrete `easygraph.model.hypergraphs.hgnn` import and surface any actual missing dependency. [TS-014](#ts-014) |
| Word2Vec rejects `size`, `iter`, or `skip_gram_params` | Old/nested keyword style | Pass current flat keywords such as `epochs`. Use EasyGraph `dimensions`. [TS-015](#ts-015) |
| Drawing raises `NameError: Number` | Missing import in a numeric-color branch | Use a checked explicit color/fixture or Matplotlib artists. See [visualization](visualization.md). [TS-016](#ts-016) |
| CUDA torch imports but graph routine uses CPU | Tensor support does not establish EGGPU dispatch | Inspect actual backend and build as described in [execution](execution.md). [TS-017](#ts-017) |

Run numerical checks after correcting a problem, including IDs, isolates,
directedness, weight semantics and output type. A previously known deviation
should cease being reported when fixed. Unexpected partial attribute loss or
topology changes should fail validation instead of being accepted as the old bug.

An import-only check is insufficient for optional packages. First reproduce a
minimal workload using the installed NumPy/SciPy/Gensim/PyTorch versions. If a
dependency mismatch is confirmed, use the project's dependency workflow and
record the selected compatible versions. Do not upgrade the active environment
speculatively. GPU, multigraph, ML training and file formats beyond the tested
fixtures retain their own validation requirements.

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### TS-001

Recommendation · [Python-EasyGraph 1.6.3 1.6.3, Files and installation](https://pypi.org/project/Python-EasyGraph/1.6.3/) · `__init__.py:L1-L17` · `classes/graph.py:L1564-L1576` · Check `example:1`, `runtime:environment`

### TS-002

API · `classes/graph.py:Graph.nodes_subgraph L1372–1405` · Check `check_subgraph_matrix`

### TS-003

Deviation · `utils/convert_to_matrix.py:to_scipy_sparse_array L18–143` · Check `probe_sparse`

### TS-004

Deviation · `utils/convert_to_matrix.py:to_scipy_sparse_array L18–143` · Check `probe_sparse`, `check_sparse_weight_normalization`

### TS-005

API · `classes/graph.py:Graph.node_index L252–264` · `functions/centrality/closeness.py:closeness_centrality L26–105` · Check `check_centrality`

### TS-006

Deviation · `functions/centrality/closeness.py:closeness_centrality L26–105` · Check `probe_closeness`

### TS-007

Deviation · `classes/graph.py:Graph.degree L380–426` · Check `diagnose_degree_cache`, `check_degree_modes`

### TS-008

Deviation · `convert.py:to_networkx L292–324` · `convert.py:from_networkx L327–355` · Check `check_networkx_attribute_loss`

### TS-009

Limitation · `convert.py:to_pyg L400–448` · `convert.py:to_dgl L358–376`

### TS-010

API · `classes/hypergraph.py:Hypergraph.__init__ L54–104` · Check `check_hypergraph`

### TS-011

API · `classes/hypergraph.py:Hypergraph.e L670–681` · Check `check_hypergraph`

### TS-012

Limitation · `utils/HIF.py:_get_hif_validator L35–47` · Check `check_hif_offline_roundtrip`

### TS-013

Deviation · `utils/HIF.py:hypergraph_to_hif L50–196` · Check `probe_hif`

### TS-014

Observation · `_optional.py:optional_torch_modules L45–58` · `model/__init__.py:L1-L10` · Check `probe_model`

### TS-015

API · [Word2vec embeddings online API, Word2Vec constructor](https://radimrehurek.com/gensim/models/word2vec.html) · `functions/graph_embedding/node2vec.py:learn_embeddings L295–308` · Check `probe_embeddings`

### TS-016

Deviation · `functions/drawing/drawing.py:L673-L685` · Check `probe_color`

### TS-017

Limitation · `@sdist/CMakeLists.txt:L5-L19` · `utils/decorators.py:hybrid L144–159`
