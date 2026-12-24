# EasyGraph 0.3.1

This community candidate helps an agent select a graph representation, run and
check EasyGraph computations, debug a migration, or assess execution costs.
It is locally authored. No review, signature or endorsement by EasyGraph,
NVIDIA or the other design references is implied.

**Inputs.** A question or existing workflow, data and available metadata, a
Python environment for executable work, and any required output or backend.
Use English or Chinese. Preserve the user's tool choice and data constraints.

**Outputs.** A justified graph and metric, runnable work or a diagnosis,
external-ID aligned results, assumptions and relevant checks. Report
unavailable capabilities explicitly. A structural position alone cannot
establish behavioral influence.

**Runtime.** The name is `easygraph`. Start with [SKILL.md](SKILL.md). For
local use from a trusted copy, extract the folder under the agent's skills
directory. Keep the relative structure intact. No credentials or model service
are needed by the included scripts. The Python distribution is
`Python-EasyGraph`. Specialist examples need their documented dependencies.
Use a project interpreter and inspect a checkout before executing code.
The bundled helpers do not install packages. The HIF fixture isolates a
schema download and does not test schema compliance.

**Version boundaries.** The reference is the 1.6.3 Linux CPython 3.11 wheel.
Observed numerical discrepancies and demonstration limits are recorded
separately in [validation](VALIDATION.md). Large-scale performance, production
model training, other platforms and GPU execution of EasyGraph need independent
tests. A local inference experiment does not validate EGGPU.

**Maintenance.** Update the [source record](references/sources-and-versions.md)
and run the documented contracts on a version change. Keep evaluation material
separate from runtime instructions. Use the questions in
[evals.json](evals/evals.json) and [trigger-evals.json](evals/trigger-evals.json)
only for evaluation. They include expected answers.
