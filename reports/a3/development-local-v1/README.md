# A3 development comparison

Model: `qwen3:4b`; Ollama `0.40.21`.
Run: 2026-12-11T17:23:32.427125+09:00 to 2026-12-11T17:33:30.072298+09:00.
Model digest: `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.

**Development results against provisional AI-assisted references; not a held-out score.**
All selected failure references are collision. Fixed-taxonomy macro-F1 averages
over four failure types (absent classes score zero), so perfect collision
classification alone yields 0.25. Cause macro-F1 averages over six types.
Supported-class macro-F1 is secondary and reported separately.

| Method | Valid / expected | Failure macro-F1 (4) | Cause macro-F1 (6) | Evidence hits | Mean latency (s) | API USD/run |
|---|---:|---:|---:|---:|---:|---:|
| rules | 10/10 | 0.2500 | 0.2468 | 0/10 | 0.0032 | 0.0000 |
| tools | 10/10 | 0.2500 | 0.1250 | 2/10 | 55.2610 | 0.0000 |
| summary_only | 10/10 | 0.2500 | 0.1250 | 0/10 | 4.3008 | 0.0000 |

Evidence hit: interval IoU >= 0.5; failures remain misses. Missing reference
fields are excluded per metric with explicit IDs in results.json. The A2 evidence
windows remain provisional; disagreement does not establish which judgment is right.
API fees exclude electricity/hardware. Unknown costs are not treated as zero.

## Per-method confusion matrices

Rows are reference labels, columns are predictions. Invalid/abstention is a column.

### rules

Invalid IDs: []
Excluded reference IDs: {'failure_type': [], 'likely_cause': [], 'evidence': []}

failure_type; matches: 10/10; supported-class macro-F1: 1.0000

| Reference | collision | off_road | near_miss | stalled | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|
| collision | 10 | 0 | 0 | 0 | 0 |
| off_road | 0 | 0 | 0 | 0 | 0 |
| near_miss | 0 | 0 | 0 | 0 | 0 |
| stalled | 0 | 0 | 0 | 0 | 0 |

likely_cause; matches: 7/10; supported-class macro-F1: 0.4935

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 5 | 0 | 0 | 0 | 0 | 1 | 0 |
| ego_lane_change_conflict | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 2 | 0 |


### tools

Invalid IDs: []
Excluded reference IDs: {'failure_type': [], 'likely_cause': [], 'evidence': []}

failure_type; matches: 10/10; supported-class macro-F1: 1.0000

| Reference | collision | off_road | near_miss | stalled | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|
| collision | 10 | 0 | 0 | 0 | 0 |
| off_road | 0 | 0 | 0 | 0 | 0 |
| near_miss | 0 | 0 | 0 | 0 | 0 |
| stalled | 0 | 0 | 0 | 0 | 0 |

likely_cause; matches: 6/10; supported-class macro-F1: 0.2500

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| ego_lane_change_conflict | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 2 | 0 | 0 | 0 | 0 | 0 | 0 |


### summary_only

Invalid IDs: []
Excluded reference IDs: {'failure_type': [], 'likely_cause': [], 'evidence': []}

failure_type; matches: 10/10; supported-class macro-F1: 1.0000

| Reference | collision | off_road | near_miss | stalled | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|
| collision | 10 | 0 | 0 | 0 | 0 |
| off_road | 0 | 0 | 0 | 0 | 0 |
| near_miss | 0 | 0 | 0 | 0 | 0 |
| stalled | 0 | 0 | 0 | 0 | 0 |

likely_cause; matches: 6/10; supported-class macro-F1: 0.2500

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| ego_lane_change_conflict | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 2 | 0 | 0 | 0 | 0 | 0 | 0 |

## Per-run inspection

| Episode | Method | Status | Reference cause | Predicted cause | Evidence | IoU | Seconds | API USD |
|---|---|---|---|---|---|---:|---:|---:|
| episode-000006 | rules | ok | ego_lane_change_conflict | uncertain | [27.0, 32.0] | 0.4000 | 0.0020 | 0.0000 |
| episode-000174 | rules | ok | uncertain | uncertain | [30.0, 35.0] | 0.4000 | 0.0070 | 0.0000 |
| episode-000162 | rules | ok | uncertain | uncertain | [28.0, 33.0] | 0.4000 | 0.0021 | 0.0000 |
| episode-000034 | rules | ok | longitudinal_closing | longitudinal_closing | [2.0, 7.0] | 0.4000 | 0.0050 | 0.0000 |
| episode-000028 | rules | ok | ego_lane_change_conflict | uncertain | [1.0, 6.0] | 0.4000 | 0.0009 | 0.0000 |
| episode-000065 | rules | ok | longitudinal_closing | longitudinal_closing | [3.0, 8.0] | 0.4000 | 0.0056 | 0.0000 |
| episode-000009 | rules | ok | longitudinal_closing | longitudinal_closing | [2.0, 7.0] | 0.4000 | 0.0018 | 0.0000 |
| episode-000069 | rules | ok | longitudinal_closing | longitudinal_closing | [2.0, 7.0] | 0.4000 | 0.0013 | 0.0000 |
| episode-000171 | rules | ok | longitudinal_closing | uncertain | [0, 5.0] | 0.2000 | 0.0009 | 0.0000 |
| episode-000147 | rules | ok | longitudinal_closing | longitudinal_closing | [3.0, 8.0] | 0.4000 | 0.0051 | 0.0000 |
| episode-000006 | tools | ok | ego_lane_change_conflict | longitudinal_closing | [31.0, 32.0] | 0.5000 | 117.7215 | 0.0000 |
| episode-000174 | tools | ok | uncertain | longitudinal_closing | [35.0, 35.0] | 0.0000 | 74.8892 | 0.0000 |
| episode-000162 | tools | ok | uncertain | longitudinal_closing | [32.0, 33.0] | 0.5000 | 132.5499 | 0.0000 |
| episode-000034 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 73.2668 | 0.0000 |
| episode-000028 | tools | ok | ego_lane_change_conflict | longitudinal_closing | [0.0, 1.0] | 0.0000 | 83.3143 | 0.0000 |
| episode-000065 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 15.3059 | 0.0000 |
| episode-000009 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 11.2172 | 0.0000 |
| episode-000069 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 14.2046 | 0.0000 |
| episode-000171 | tools | ok | longitudinal_closing | longitudinal_closing | [2.0, 3.0] | 0.0000 | 13.4548 | 0.0000 |
| episode-000147 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 16.6858 | 0.0000 |
| episode-000006 | summary_only | ok | ego_lane_change_conflict | longitudinal_closing | [1.0, 32.0] | 0.0645 | 6.3276 | 0.0000 |
| episode-000174 | summary_only | ok | uncertain | longitudinal_closing | [32.0, 33.0] | 0.0000 | 5.5452 | 0.0000 |
| episode-000162 | summary_only | ok | uncertain | longitudinal_closing | [0.0, 33.0] | 0.0606 | 6.6149 | 0.0000 |
| episode-000034 | summary_only | ok | longitudinal_closing | longitudinal_closing | [1.0, 7.0] | 0.3333 | 1.6245 | 0.0000 |
| episode-000028 | summary_only | ok | ego_lane_change_conflict | longitudinal_closing | [0.0, 6.0] | 0.3333 | 12.3191 | 0.0000 |
| episode-000065 | summary_only | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 2.1974 | 0.0000 |
| episode-000009 | summary_only | ok | longitudinal_closing | longitudinal_closing | [0.0, 7.0] | 0.2857 | 1.6599 | 0.0000 |
| episode-000069 | summary_only | ok | longitudinal_closing | longitudinal_closing | [3.0, 4.0] | 0.0000 | 2.0910 | 0.0000 |
| episode-000171 | summary_only | ok | longitudinal_closing | longitudinal_closing | [2.0, 3.0] | 0.0000 | 1.9933 | 0.0000 |
| episode-000147 | summary_only | ok | longitudinal_closing | longitudinal_closing | [0.0, 8.0] | 0.2500 | 2.6356 | 0.0000 |

## Protocol and limitations

- Threshold rules see all sanitized states. Tools LLM sees the same summary as
  the ablation plus one model-selected short state window; summary-only sees no states.
- The required-tool workflow enforces both successful tools before final output.
  The model chooses order/window ID; this is not spontaneous native function calling.
- Fixed JSON schema constrains categories; validation checks evidence bounds.
- One neutral warm-up precedes the batch. LLM order alternates by episode;
  prompt caching and input size still affect latency. This is a single local run.
- Failed runs are retained, with no whole-run retries. Partial results checkpoint per run.
- Evaluation IDs were not loaded. Development observations were already exposed;
  references are AI-assisted and not independent gold truth.
- Class coverage is inadequate to claim broad failure-type detection performance.
- Review disagreements and evidence manually before freezing the final protocol.

## Reproduce

From the repository root, with the project environment active:

```bash
PYTHONPATH=src python -m adlab.triage.run_local \
  --observations outputs/a3-observations-v1/episodes \
  --split annotations/triage-v0/a3-split.json \
  --references annotations/triage-v0/first-pass.jsonl \
  --output outputs/a3-development-local-reproduction
python tools/report_triage_comparison.py \
  --source outputs/a3-development-local-reproduction \
  --output reports/a3/development-local-reproduction
```

Use new directories. metadata.json records hashes, settings, warm-up policy and
model/runtime identity. Reproducible commands do not guarantee bitwise-identical
local inference across machines or runtime versions.


## Interpretation of this development run

- All 30 predictions passed validation. Every tools run successfully used both
  required tools; this is enforced workflow coverage, not independent agent skill.
- Failure type matched 10/10 for each method. Since references and predictions
  are all collision, this does not test separation of the other failure types.
- Cause matches: rules 7/10, tools 6/10, summary-only 6/10. Both LLM modes predicted
  longitudinal_closing on all ten cases. Additional state access did not improve
  cause classification in this run; the cause confusion matrices are identical.
- Tools evidence hit 2/10 (episode-000006 and episode-000162); rules and summary-only
  hit 0/10. Rules use broader windows, which can overlap the reference yet fail
  the IoU threshold. This is not equivalent to having found no relevant evidence.
- The two evidence hits are both cause disagreements: temporal overlap alone does
  not establish a correct explanation.
- The LLM disagreements are episode-000006 and episode-000028 (reference:
  ego_lane_change_conflict), plus episode-000174 and episode-000162 (reference:
  uncertain). These require raw-state review and human adjudication; do not change
  the references simply to match a model or claim either side is automatically right.
- Mean measured latency: rules 0.0032 s, tools 55.2610 s, summary-only 4.3008 s.
  All recorded API fees were zero. Single-run timings have the limitations above.

Verification: 133 tests passed (20.02 s), Ruff passed, trace_check passed.
Next: review the four LLM disagreements and evidence choices on development data,
then decide whether to revise the protocol before freezing the held-out evaluation.
Issue #11 is not yet complete, and A2 reference-quality limitations remain.
