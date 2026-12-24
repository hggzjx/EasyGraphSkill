# EasyGraph Skill 0.3.1 validation

Version 0.3.1 uses an English description for skill selection. It retains
the instruction to answer in the user's language and the bilingual evaluation
cases. The effect on automatic selection has not been measured.

The results below describe the 0.3.0 validation run on 2026-12-16. The
analysis instructions, code examples and diagnostic scripts are unchanged.
The [machine-readable record](evals/validation.json) includes the 0.3.1
file hashes and identifies the results carried over from 0.3.0.
The [source record](references/sources-and-versions.md) identifies the release
artifacts. Digests identify bytes without authenticating a publisher.

## Repeat the checks

Run these commands from the skill folder in the target environment.

```bash
python scripts/check_environment.py
python scripts/inspect_api.py Graph.degree
python scripts/inspect_api.py Hypergraph.get_linegraph --probe
python scripts/smoke_check.py --all
```

Use `--help` to list probes. A probe shows the observed result without judging
its correctness. The smoke suite checks numerical and structural contracts.
A diagnostic recognizing a specific 1.6.3 deviation is counted separately.
Unexpected results fail. Missing optional dependencies can make the run
incomplete. Both failure and incompleteness produce a nonzero exit status.
Enable Python assertions. Keep logs containing local paths private.

| Smoke flags | Passing contracts | Known deviations |
|---|---:|---:|
| Default | 13 | 1 |
| `--social` | 21 | 3 |
| `--hypergraph` | 19 | 4 |
| `--interop` | 18 | 2 |
| `--all` | 32 | 7 |

Each row includes the default tests. The 32 distinct checks cover ordinary
graphs, centrality and paths, matrices, hypergraphs, structural holes,
communities, file formats and conversion. The Karate Club BFS check compares
all 34 sources against an independent queue traversal.

## Seven reproduced deviations

| Operation in 1.6.3 | Observed failure | Checked response on the fixture |
|---|---|---|
| Undirected degree | A second weight mode reuses an earlier result | Use a fresh copy for each [degree mode](references/graph-analysis.md) |
| Weighted line graph at s=2 | An overlap-1 edge and zero-weight loops survive | Check intersections. Use the [unweighted projection](references/hypergraphs.md) for connectivity |
| Hyperedge s-components | Overlap-1 hyperedges merge at s=2 | Compute components on the verified unweighted line graph |
| Vertex s-components | The threshold is lost | Use a fresh unweighted clique expansion and check the vertices |
| Unweighted effective size | Three-leaf hub scores 1 instead of 3 | Verify the [unit-strength route](references/structural-holes.md) and retain undefined isolates |
| Louvain with a custom strength key | Weighted modularity is −9/22 for the returned four-cycle partition | Normalize into `weight` on a [copy](references/community-detection.md). Independent Q is 9/22 |
| NetworkX converters | Both directions lose node and edge attributes | [Copy attributes explicitly](references/data-interop.md) and recheck structure and values |

These counts describe the diagnostic suite. Other boundaries are documented
separately. For example, sparse subset conversion needs an induced graph,
and the compiled connected-components call on four string IDs returned one
dictionary group containing two integers, omitting two singletons. The Python
path returned the three expected groups. A compiled module being loaded says
nothing about dispatch of an unrelated algorithm.

## Evidence audit and independent exercises

The 13 reference pages contain 127 claim IDs. Two independent AI reviews
checked complementary sets of 77 and 50 items against the stated scope.
The validation archive includes exact locators and digests, source metadata,
29 distinct related upstream tests, notes on 23 disagreements and boundaries,
and separate results for 9 targeted probes. The pages distinguish theory,
implementation, observations, deviations, limitations and recommendations.
A check may cover only part of an entry. A passing diagnostic may reproduce
a defect in this pinned release.

Of 688 upstream definitions across 71 files, 287 were selected for execution.
286 passed. The GraphML writer test requiring lxml.etree skipped in setup.
The independent scalar GraphML round trip ran successfully without lxml.
Read the evidence beside each claim before generalizing a result.

The local release checks cover 24 runnable examples in isolated working
directories, 28 runtime checks including 12 API probes, 90 numerical cases
and 20 deliberate defects in copies of the evidence. The numerical cases
reuse 10 prior tasks and seven solver families. The 30 task specifications
and 60 bilingual trigger cases are evaluation inputs. Their presence does
not imply a new triggering experiment.

A separate agent received 12 new questions with their topics and no evaluator
files. All 12 final outputs passed the checks after iteration. The hypergraph
exercise exposed a mutation of input lists. The final page explains the
copying step. The exercise is a small development check. It gives no estimate
of first-attempt accuracy.

Qwen2.5-3B-Instruct was used only as a tokenizer for context budgeting.
The earlier 0.2.0 model results apply only to that historical evaluation.
No Qwen weights were loaded or new model accuracy measured here.

## Scope and replay

See the companion `easygraph-0.3.0-validation.zip` for the Chinese report,
paper bibliography, claims, official test index, review records, saved
exercises and `reproduce.sh`. It is optional for everyday use. Its replay
expects both official archives and the documented dependencies. Never point
this 1.6.3 replay at an unreviewed release and assume compatibility.

Testing used Linux x86-64, CPython 3.11.16 and the wheel identified in the
[source record](references/sources-and-versions.md). Neither GPU execution
nor distributed scaling, production model training, arbitrary file formats,
general backend parity or other versions were validated. Memory estimates
are arithmetic only.
