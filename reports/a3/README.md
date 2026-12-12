# A3 development baseline evidence

These are development results against 10 provisional, previously inspected A2
references, not unseen-test or final gold performance. The evaluation subset has now been run; see the evaluation section below. All three methods have completed the development comparison
linked below; the initial rules-only results are retained for provenance.

| Method / model | Date (Asia/Seoul) | Failure macro-F1 (4 fixed classes) | Supported-class failure F1 | Cause macro-F1 (6 fixed classes) | Evidence hit rate | Mean latency/run | API cost/run |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fixed threshold rules v0.1 / no model | 2026-12-09 | 0.2500 | 1.0000 | 0.2468 | 0/10 (0%) | 0.147 ms | $0 |

Rules classify all ten references as collision correctly. All reference failures
are collision; unsupported classes contribute zero under the declared macro
convention. The resulting 0.25 must not be described as 25% accuracy. It does
not establish performance on near_miss, off_road or stalled.

Cause predictions match 7/10 labels. For the three supported factor classes,
macro-F1 is 0.4935. The compact confusion matrix is below; the full fixed-class
matrices, exclusions and per-episode outcomes are in rules-development-v1.json.

| Reference factor / predicted factor | longitudinal_closing | ego_lane_change_conflict | uncertain |
| --- | --- | --- | --- |
| longitudinal_closing | 5 | 0 | 1 |
| ego_lane_change_conflict | 0 | 0 | 2 |
| uncertain | 0 | 0 | 2 |

Evidence hit requires interval IoU >= 0.5. The baseline returns [event−5s,
event+2s], clipped to episode bounds, following the guide's default window.
The existing development reference windows are shorter, so every pair falls
below the threshold. This is window disagreement, not proof that the event
was missed; the reference windows still need full verification. No thresholds
were adjusted after viewing these results.

## Fixed decision rules

Reuse DAT-002 thresholds (TTC < 1.5s, speed < 1m/s for 5s) and observed
crashed/on_road flags. Choose first collision if any, otherwise earliest
qualifying event, with the existing taxonomy tie order.

For collision/near_miss, use only pre-event states. Detect ego lateral motion
when displacement projected perpendicular to its earlier heading is >= 1m
between the two preceding samples. Detect closing if the immediately preceding
state has a same-lane vehicle 0 < projected centre distance <= 30m ahead and
projected closing speed > 0.5m/s. If exactly one condition holds, select its
factor; otherwise select uncertain. Off-road maps to road_boundary_conflict,
stalled to sustained_low_speed. No event yields an abstention.
These are deliberately simple lab heuristics, not validated causal attribution.
They may miss manoeuvres occurring in the final transition or curved-road effects.
No language model or reference-dependent decision is used.

## Reproduce

First generate the observation export using docs/triage-evaluation-plan.md.
From the repository root, with the project environment active:

```bash
PYTHONPATH=src python -m adlab.triage.run_rules \
  --observations outputs/a3-observations-v1/episodes \
  --split annotations/triage-v0/a3-split.json \
  --references annotations/triage-v0/first-pass.jsonl \
  --subset development \
  --output outputs/a3-rules-development-v2
```

Use a fresh output directory. Predictions run before reference labels are read
by the scorer. File hashes, code hashes, config, runtime, timestamp and git
dirty status are recorded. The recorded run used uncommitted implementation
files; code hashes identify those exact modules. Commit before final evaluation.

Latency measures the prediction call including event detection and output
validation, excluding disk reads and scoring. It is a single small local run,
not a stable performance estimate. API cost is zero; compute cost was not measured.
All ten runs produced valid outputs, without abstentions or errors. The scorer
also counts invalid/missing predictions as false negatives and evidence misses,
and unknown costs as unknown rather than zero. Missing reference fields are
excluded per metric with explicit IDs and denominators.

Verification: 104 tests passed, Ruff passed, strict traceability passed.
Next: implement the LLM runner and summary-only ablation, select a model and
budget, freeze all methods, then compare on the evaluation subset.


## Local LLM progress

The local Ollama adapter and summary-only ablation now pass development protocol
checks on one highway and one merge episode. See
[local-smoke-v7.md](local-smoke-v7.md) for results and the constrained window-menu
workflow. These checks do not replace the rules/agent/ablation benchmark; batch
metadata, development evaluation and a frozen evaluation run remain pending.


## Development comparison completed

[development-local-v1/README.md](development-local-v1/README.md) contains the
10-episode rules/tools/summary-only comparison, confusion matrices, per-run results,
model/date/digest, and commands. Cause matches were 7/10, 6/10 and 6/10 respectively;
evidence hits were 0/10, 2/10 and 0/10. Both LLM modes predicted one cause throughout.
These are development results against provisional references, not final acceptance
or held-out scores. Review disagreements before freezing the next experiment.


## Development disagreement review

[disagreement-review.md](development-local-v1/disagreement-review.md) records
AI-assisted review of four cause disagreements. Primary reference factors and
evaluation results are unchanged. Episode-000028 needs a rationale erratum
(ego lane 1→2, not 3→2); two primary-factor cases remain unresolved.


## Evaluation protocol

The local runner supports `--subset evaluation` with a mandatory
[protocol lock](evaluation-protocol-v1.json). Code, local model/runtime and frozen
reference/split identities must match before evaluation starts. Execution commands
are in [the evaluation plan](../../docs/triage-evaluation-plan.md#frozen-evaluation-protocol-v1-2026-12-11).
The preparation step did not run evaluation; the subsequent execution is recorded below.


## Evaluation completed (2026-12-12)

[evaluation-local-v1/README.md](evaluation-local-v1/README.md) contains all 30
validated results, model identity/date, fixed-class confusion matrices and
reproduction commands. Cause matches: rules 5/10, tools 4/10, summary-only 4/10.
Evidence hits: 1/10, 2/10, 2/10. Failure-type matches: 10/10, 9/10, 10/10.
Mean completed-run latency: 0.0013 s, 52.3941 s, 3.0113 s; local API fees $0.
The run was recovered after an infrastructure interruption (8 checkpoints kept,
22 appended); unknown interrupted usage/time is excluded, as disclosed in the
report. All references remain provisional and previously exposed. No broad
failure-class generalization or independent gold accuracy is claimed.

Recovery validation: 138 tests passed; Ruff and trace_check passed. Source
checkpoint preservation, 30 unique pairs and both required tools in all ten
tools runs were checked. Final PR review
remain pending; this does not close issue #11 or #10.

## Post-evaluation review

The ten-case [disagreement review](evaluation-local-v1/disagreement-review.md) separates observed model errors, unresolved primary-factor ambiguity and evidence-window misses. Frozen labels and predictions remain unchanged.
