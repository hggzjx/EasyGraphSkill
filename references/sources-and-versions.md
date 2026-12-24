# Reading the evidence in EasyGraph skill 0.3.1

Reviewed 2026-12-16. This is a community skill. Its workflow takes design
ideas from [NVIDIA cuGraph](https://github.com/NVIDIA/skills/blob/ae5b5c7bd21eb708262a10331b953f9f002ac56b/skills/accelerated-computing-cugraph/SKILL.md).
Neither NVIDIA nor EasyGraph has endorsed this release.

## Trace a result

1. Open the claim link beside the recommendation. Its entry gives the primary
   locator, the type of evidence and any relevant test or check. Follow the
   paper for the mathematical definition, including graph and weight assumptions.
2. Interpret every bare source path relative to `easygraph/` in the pinned
   distribution. `@sdist/` starts at the source archive root. Use the symbol and
   line range to inspect the implementation. The
   [official reference](https://easy-graph.github.io/docs/reference.html) is
   labelled 1.4.1. Use it for terminology and documented intent. The
   [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/) determines
   the version studied here. [SRC-001](#src-001)
3. An upstream test is related evidence only. Read its assertions. A passing
   membership test cannot validate a weighted score. A skipped, empty or
   print-only case supplies no numerical guarantee. `example:N` counts Python
   blocks on that page from one. The `check_` and `diagnose_` functions are
   local checks run by `scripts/smoke_check.py --all`. Other probes and the
   full test IDs are in the separate 0.3.0 validation archive.
4. Cite the paper and locator, or name the artifact, path and symbol. Give the
   observed value and fixture separately. For example, the
   [star discrepancy](structural-holes.md#sh-006) concerns the unweighted
   shortcut. Never turn a local workaround into a universal rule.

## Frozen inputs

[PyPI metadata](https://pypi.org/pypi/Python-EasyGraph/1.6.3/json) identifies
the artifacts published on 2026-10-12. Both archives contain identical
`easygraph/` Python sources in this comparison. No Git tag or commit was
inferred. A local 1.6.2 checkout and the moving upstream branch are excluded.
[SRC-002](#src-002)

| File | SHA-256 |
|---|---|
| `python_easygraph-1.6.3-cp311-cp311-manylinux_2_28_x86_64.whl` | `3830d20534219130386dd5e9fae855ddcfe9ad991f27c95ee8da6652061645a7` |
| `python_easygraph-1.6.3.tar.gz` | `8a4c063072d317ee00a91ff537ab468684a5135d86b2acaca138d567f6d94733` |

## Refresh

For another release, compare the relevant symbols, tests and build options.
Recheck affected examples and counterexamples before keeping a workaround.
Recheck pinned citations when updating a paper or a documentation page. Record
unresolved conflicts and any dependency skips. See [validation](../VALIDATION.md)
for results, boundaries and the companion archive.

<!-- evidence: generated from reviewed claims -->

## Evidence

Paths start under `easygraph/` in the [1.6.3 release](https://pypi.org/project/Python-EasyGraph/1.6.3/).

### SRC-001

Limitation · [EasyGraph reference 1.4.1, Reference header](https://easy-graph.github.io/docs/reference.html) · [Python-EasyGraph 1.6.3 1.6.3, Release and files](https://pypi.org/project/Python-EasyGraph/1.6.3/)

### SRC-002

Observation · [Python-EasyGraph 1.6.3 1.6.3, File details and SHA-256 digests](https://pypi.org/project/Python-EasyGraph/1.6.3/) · Check `archive:parity`
