# Embeddings and graph learning in EasyGraph 1.6.3

## Choose the walk and the training objective separately

DeepWalk learns from truncated walks via Skip-gram. In node2vec, p controls
return bias and q changes exploration away from the previous vertex. These
are algorithm choices, separate from the embedding dimension.
[GL-001](#gl-001)

Both calls return two dictionaries keyed by original ID. Stack the vectors in
a declared order. The DeepWalk walk samples neighbors uniformly. Node2vec
accepts `p`, `q`, `weight_key` and defaults to ignoring weights. Before using
a weight key, check every edge and require positive transition mass.
[GL-002](#gl-002)

**Select Skip-gram explicitly with `sg=1`.** In this build, the shared helper
passes keywords through to Gensim. Omitting `sg` selected CBOW in our DeepWalk
probe. Pass `epochs` directly and use `dimensions` without a conflicting
`vector_size`. The nested `skip_gram_params` and `iter` in the old docstring
are unsafe here. Node2vec consumes `workers` for walks. Only the DeepWalk
call below forwards that argument to Word2Vec.
[GL-003](#gl-003)

```python
import random
import numpy as np
import easygraph as eg

random.seed(7)
np.random.seed(7)
G = eg.Graph()
G.add_nodes(["a", "b", "c", "solo"])
G.add_edges_from([("a", "b"), ("b", "c")])
vectors, neighbors = eg.deepwalk(
    G, dimensions=4, walk_length=4, num_walks=2,
    min_count=1, workers=1, sg=1, epochs=1, seed=7,
)
order = list(G.nodes)
X = np.stack([vectors[node] for node in order])
assert set(vectors) == set(order) == set(neighbors)
assert X.shape == (4, 4) and np.isfinite(X).all()
```

Report seeds, package versions and thread settings. Budget up to
`nodes × num_walks × walk_length` tokens for positive lengths. Early stops
can shorten walks. Compare downstream scores or pair similarities across
seeds. This tiny example tests shape, keys and finiteness, including an isolate.
[GL-004](#gl-004)

## CPU hypergraph forward pass

HGNN propagates features through a hypergraph incidence structure. Its paper
describes the operator. The implementation below stacks two HGNNConv layers.
[GL-005](#gl-005)
[GL-006](#gl-006)

```python
import torch
import easygraph as eg
from easygraph.model.hypergraphs.hgnn import HGNN

torch.manual_seed(7)
H = eg.Hypergraph(num_v=4, e_list=[[0, 1], [1, 2]], merge_op="sum")
external_ids = ["a", "b", "c", "solo"]
X = torch.eye(4, 3, dtype=torch.float32)
model = HGNN(in_channels=3, hid_channels=4, num_classes=2, drop_rate=0.0)
model.eval()
with torch.no_grad():
    logits = model(X, H)
assert len(external_ids) == H.num_v == X.shape[0]
assert logits.shape == (4, 2) and torch.isfinite(logits).all()
```

The concrete import worked when `easygraph.model` did not expose `HGNN`.
Check optional imports in your own environment. Other models need their own
constructor, output and dependency checks.
[GL-007](#gl-007)

For training, define the label map, task, split and leakage rules first. Exclude
held-out targets and future information from input construction. Align masks
and labels with the feature rows. Compute loss on training rows and report
held-out performance against a baseline. Finite outputs establish no accuracy,
convergence, training scalability or GPU execution.

## Tensors at the PyG or DGL boundary

Preserve the directed edge order and count isolates explicitly. Validate
features, masks and labels against the same map. This constructs tensors only.
See [conversion risks](data-interop.md).
[GL-008](#gl-008)

```python
import torch
import easygraph as eg

G = eg.DiGraph()
G.add_nodes(["source", "target", "solo"])
G.add_edge("source", "target", weight=2.0)
order = list(G.nodes)
index = {node: i for i, node in enumerate(order)}
edges = list(G.edges)
edge_index = torch.tensor([(index[u], index[v]) for u, v, _ in edges],
                          dtype=torch.long).reshape(-1, 2).T.contiguous()
edge_weight = torch.tensor([a.get("weight", 1.0) for _, _, a in edges])
num_nodes = len(order)
assert edge_index.shape == (2, 1) and edge_weight.tolist() == [2.0]
assert num_nodes == 3 and order[2] == "solo"
assert edge_index.max().item() < num_nodes
```

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/). See [how to read the checks](sources-and-versions.md).

### GL-001

Theory · [Perozzi 2014, Algorithms 1–2](https://arxiv.org/pdf/1403.6652) · [Grover 2016, §3.2.2, Search bias](https://cs.stanford.edu/people/jure/pubs/node2vec-kdd16.pdf)

### GL-002

API · `functions/graph_embedding/deepwalk.py:deepwalk L14–74` · `functions/graph_embedding/deepwalk.py:_deepwalk_walk L89–103` · `functions/graph_embedding/node2vec.py:node2vec L12–118` · `functions/graph_embedding/node2vec.py:_get_alias_edge L204–227` · Related `test_deepwalk.py::test_deepwalk_output_structure` (asserted, pass) · Related `test_deepwalk.py::test_deepwalk_similarity_keys_match_nodes` (asserted, pass) · Check `probe_embeddings`, `example:1`

### GL-003

Observation · [Word2vec embeddings online API, Word2Vec parameters sg, workers, epochs and vector_size](https://radimrehurek.com/gensim/models/word2vec.html) · `functions/graph_embedding/deepwalk.py:deepwalk L14–74` · `functions/graph_embedding/node2vec.py:node2vec L12–118` · `functions/graph_embedding/node2vec.py:learn_embeddings L295–308` · Check `probe_embeddings`, `example:1`

### GL-004

Recommendation · `functions/graph_embedding/deepwalk.py:simulate_walks L77–86` · `functions/graph_embedding/deepwalk.py:_deepwalk_walk L89–103` · Check `example:1`

### GL-005

Theory · [Feng 2019, Spectral convolution on hypergraph, p. 3561, Eqs. (10)–(11)](https://cdn.aaai.org/ojs/4235/4235-13-7289-1-10-20190705.pdf)

### GL-006

API · `model/hypergraphs/hgnn.py:HGNN.__init__ L18–33` · `model/hypergraphs/hgnn.py:HGNN.forward L35–45` · Check `example:2`

### GL-007

Observation · `model/__init__.py:L1-L10` · `_optional.py:optional_torch_modules L45–58` · Check `probe_model`, `example:2`

### GL-008

Recommendation · [torch_geometric.data.Data latest, Data.num_nodes warning](https://pytorch-geometric.readthedocs.io/en/latest/generated/torch_geometric.data.Data.html) · `convert.py:to_pyg L400–448` · `convert.py:to_dgl L358–376` · Check `example:3`
