# A3 evaluation comparison

Model: `qwen3:4b`; Ollama `0.40.21`.
Run: 2026-12-11T23:08:11.821298+09:00 to 2026-12-12T10:30:20.783468+09:00.
Model digest: `359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.

**Evaluation results against provisional AI-assisted references; not independent unseen gold.**
All selected failure references are collision. Fixed-taxonomy macro-F1 averages
over four failure types (absent classes score zero), so perfect collision
classification alone yields 0.25. Cause macro-F1 averages over six types.
Supported-class macro-F1 is secondary and reported separately.

| Method | Valid / expected | Failure macro-F1 (4) | Cause macro-F1 (6) | Evidence hits | Mean latency (s) | API USD/run |
|---|---:|---:|---:|---:|---:|---:|
| rules | 10/10 | 0.2500 | 0.1861 | 1/10 | 0.0013 | 0.0000 |
| tools | 10/10 | 0.2368 | 0.1576 | 2/10 | 52.3941 | 0.0000 |
| summary_only | 10/10 | 0.2500 | 0.0952 | 2/10 | 3.0113 | 0.0000 |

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

likely_cause; matches: 5/10; supported-class macro-F1: 0.3723

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 2 | 0 | 0 | 0 | 0 | 3 | 0 |
| ego_lane_change_conflict | 0 | 0 | 0 | 0 | 0 | 2 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 0 | 0 | 0 | 0 | 0 | 3 | 0 |


### tools

Invalid IDs: []
Excluded reference IDs: {'failure_type': [], 'likely_cause': [], 'evidence': []}

failure_type; matches: 9/10; supported-class macro-F1: 0.9474

| Reference | collision | off_road | near_miss | stalled | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|
| collision | 9 | 0 | 0 | 1 | 0 |
| off_road | 0 | 0 | 0 | 0 | 0 |
| near_miss | 0 | 0 | 0 | 0 | 0 |
| stalled | 0 | 0 | 0 | 0 | 0 |

likely_cause; matches: 4/10; supported-class macro-F1: 0.3152

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 3 | 1 | 0 | 0 | 1 | 0 | 0 |
| ego_lane_change_conflict | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 2 | 1 | 0 | 0 | 0 | 0 | 0 |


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

likely_cause; matches: 4/10; supported-class macro-F1: 0.1905

| Reference | longitudinal_closing | ego_lane_change_conflict | other_vehicle_path_conflict | road_boundary_conflict | sustained_low_speed | uncertain | invalid_or_abstention |
|---|---:|---:|---:|---:|---:|---:|---:|
| longitudinal_closing | 4 | 0 | 0 | 0 | 1 | 0 | 0 |
| ego_lane_change_conflict | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| other_vehicle_path_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| road_boundary_conflict | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| sustained_low_speed | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| uncertain | 3 | 0 | 0 | 0 | 0 | 0 | 0 |

## Per-run inspection

| Episode | Method | Status | Reference cause | Predicted cause | Evidence | IoU | Seconds | API USD |
|---|---|---|---|---|---|---:|---:|---:|
| episode-000026 | rules | ok | ego_lane_change_conflict | uncertain | [4.0, 9.0] | 0.4000 | 0.0017 | 0.0000 |
| episode-000190 | rules | ok | uncertain | uncertain | [0, 3.0] | 0.3333 | 0.0007 | 0.0000 |
| episode-000062 | rules | ok | longitudinal_closing | uncertain | [20.0, 25.0] | 0.4000 | 0.0035 | 0.0000 |
| episode-000056 | rules | ok | uncertain | uncertain | [22.0, 27.0] | 0.4000 | 0.0005 | 0.0000 |
| episode-000070 | rules | ok | longitudinal_closing | uncertain | [1.0, 6.0] | 0.4000 | 0.0008 | 0.0000 |
| episode-000127 | rules | ok | longitudinal_closing | longitudinal_closing | [1.0, 6.0] | 0.4000 | 0.0025 | 0.0000 |
| episode-000027 | rules | ok | longitudinal_closing | uncertain | [5.0, 10.0] | 0.4000 | 0.0003 | 0.0000 |
| episode-000011 | rules | ok | longitudinal_closing | longitudinal_closing | [3.0, 8.0] | 1.0000 | 0.0010 | 0.0000 |
| episode-000177 | rules | ok | uncertain | uncertain | [3.0, 8.0] | 0.4000 | 0.0009 | 0.0000 |
| episode-000159 | rules | ok | ego_lane_change_conflict | uncertain | [4.0, 9.0] | 0.4000 | 0.0007 | 0.0000 |
| episode-000026 | tools | ok | ego_lane_change_conflict | ego_lane_change_conflict | [8.0, 9.0] | 0.5000 | 48.7843 | 0.0000 |
| episode-000190 | tools | ok | uncertain | ego_lane_change_conflict | [1.0, 2.0] | 0.0000 | 129.3552 | 0.0000 |
| episode-000062 | tools | ok | longitudinal_closing | ego_lane_change_conflict | [22.0, 23.0] | 0.0000 | 54.5549 | 0.0000 |
| episode-000056 | tools | ok | uncertain | longitudinal_closing | [26.0, 27.0] | 0.5000 | 128.7591 | 0.0000 |
| episode-000070 | tools | ok | longitudinal_closing | sustained_low_speed | [1.0, 2.0] | 0.0000 | 83.1626 | 0.0000 |
| episode-000127 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 12.6104 | 0.0000 |
| episode-000027 | tools | ok | longitudinal_closing | longitudinal_closing | [0.0, 1.0] | 0.0000 | 18.4928 | 0.0000 |
| episode-000011 | tools | ok | longitudinal_closing | longitudinal_closing | [1.0, 2.0] | 0.0000 | 17.0502 | 0.0000 |
| episode-000177 | tools | ok | uncertain | longitudinal_closing | [1.0, 2.0] | 0.0000 | 15.0296 | 0.0000 |
| episode-000159 | tools | ok | ego_lane_change_conflict | longitudinal_closing | [2.0, 3.0] | 0.0000 | 16.1423 | 0.0000 |
| episode-000026 | summary_only | ok | ego_lane_change_conflict | longitudinal_closing | [0.0, 9.0] | 0.2222 | 3.0437 | 0.0000 |
| episode-000190 | summary_only | ok | uncertain | longitudinal_closing | [1.0, 3.0] | 0.5000 | 2.7723 | 0.0000 |
| episode-000062 | summary_only | ok | longitudinal_closing | longitudinal_closing | [1.0, 2.0] | 0.0000 | 4.1993 | 0.0000 |
| episode-000056 | summary_only | ok | uncertain | longitudinal_closing | [0.0, 27.0] | 0.0741 | 5.5753 | 0.0000 |
| episode-000070 | summary_only | ok | longitudinal_closing | sustained_low_speed | [3.0, 4.0] | 0.0000 | 3.0432 | 0.0000 |
| episode-000127 | summary_only | ok | longitudinal_closing | longitudinal_closing | [2.0, 3.0] | 0.0000 | 1.9346 | 0.0000 |
| episode-000027 | summary_only | ok | longitudinal_closing | longitudinal_closing | [2.0, 3.0] | 0.0000 | 2.6909 | 0.0000 |
| episode-000011 | summary_only | ok | longitudinal_closing | longitudinal_closing | [1.0, 2.0] | 0.0000 | 2.2423 | 0.0000 |
| episode-000177 | summary_only | ok | uncertain | longitudinal_closing | [6.0, 7.0] | 0.5000 | 2.3706 | 0.0000 |
| episode-000159 | summary_only | ok | ego_lane_change_conflict | longitudinal_closing | [2.0, 3.0] | 0.0000 | 2.2411 | 0.0000 |

## Protocol and limitations

- Threshold rules see all sanitized states. Tools LLM sees the same summary as
  the ablation plus one model-selected short state window; summary-only sees no states.
- The required-tool workflow enforces both successful tools before final output.
  The model chooses order/window ID; this is not spontaneous native function calling.
- Fixed JSON schema constrains categories; validation checks evidence bounds.
- One neutral warm-up precedes the batch. LLM order alternates by episode;
  prompt caching and input size still affect latency. This is a single local run.
- Failed runs are retained, with no whole-run retries. Partial results checkpoint per run.
- Only the evaluation subset was run. All reference cases were previously exposed;
  references are AI-assisted and not independent gold truth.
- Class coverage is inadequate to claim broad failure-type detection performance.
- Review disagreements separately; preserve evaluated references and predictions.

## Reproduce

From the repository root, with the project environment active:

```bash
PYTHONPATH=src python -m adlab.triage.run_local \
  --observations outputs/a3-observations-v1/episodes \
  --split annotations/triage-v0/a3-split.json \
  --references annotations/triage-v0/first-pass.jsonl \
  --subset evaluation --protocol-lock reports/a3/evaluation-protocol-v1.json \
  --output outputs/a3-evaluation-local-reproduction
python tools/report_triage_comparison.py \
  --source outputs/a3-evaluation-local-reproduction \
  --output reports/a3/evaluation-local-reproduction
```

Use new directories. metadata.json records hashes, settings, warm-up policy and
model/runtime identity. Reproducible commands do not guarantee bitwise-identical
local inference across machines or runtime versions.


## Infrastructure interruption and recovery

This is a recovered evaluation, not one uninterrupted timing experiment.
Eight checkpointed runs from `outputs/a3-evaluation-local-v1` were preserved
byte-for-byte; only the remaining 22 scheduled runs were appended into
`outputs/a3-evaluation-local-v1-recovered`. The original process had exited,
as confirmed by the user. Model/runtime, frozen source, split, reference and
observation hashes were verified unchanged. All 30 method/episode pairs are
unique; all ten tools runs successfully called both required tools.

The next uncheckpointed run may have started before disconnection. Its outcome,
usage and elapsed time are unknown. Published mean latencies describe the 30
completed checkpoints across two sessions, excluding interrupted work and both
neutral warmups; they are not total end-to-end experiment cost or wall time.
API fees are zero for local inference, but electricity/hardware are not measured.
No completed error or successful run was retried. Recovery script identity and
command are retained in metadata.json under recovery.

To reproduce the complete experiment afresh, use the normal locked evaluation
command above and a new output directory. To reproduce this recovery from the
preserved incomplete source (do not rerun over existing artifacts):

```bash
PYTHONPATH=src python tools/resume_triage_evaluation.py --source outputs/a3-evaluation-local-v1 --output outputs/a3-evaluation-local-recovery-reproduction --observations outputs/a3-observations-v1/episodes --split annotations/triage-v0/a3-split.json --references annotations/triage-v0/first-pass.jsonl --protocol-lock reports/a3/evaluation-protocol-v1.json
```

The report in this directory was actually generated with:

```bash
python tools/report_triage_comparison.py --source outputs/a3-evaluation-local-v1-recovered --output reports/a3/evaluation-local-v1
```

## Main finding

Rules match 5/10 primary-factor references versus 4/10 for each LLM mode.
Failure-type matches are 10/10, 9/10 and 10/10 respectively. Evidence-window
hits are 1/10, 2/10 and 2/10. The tool agent therefore shows no advantage over
rules in primary-factor agreement here, and no evidence-hit advantage over the
summary-only ablation. All outputs pass schema validation; that does not imply
correct diagnoses. No method was tuned after viewing evaluation outcomes.

## Post-evaluation review

The ten-case [disagreement review](disagreement-review.md) separates observed model errors, unresolved primary-factor ambiguity and evidence-window misses. Frozen labels and predictions remain unchanged.
