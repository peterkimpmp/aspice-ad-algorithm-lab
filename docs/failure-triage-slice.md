# Failure-triage slice — Epic A

Can a local LLM explain a failed simulated drive more usefully than fixed rules?
This slice compares a threshold baseline, a tool-using local agent and a
summary-only ablation. It implements the comparison in #11 and presents it for
review in #12; it does not claim completion of the independent annotation
protocol in #10.

**First limitation:** these are ten previously exposed, AI-assisted reference
cases, all labelled collision. They are provisional references, not independent
unseen gold. Agreement measures consistency with those labels, not ground-truth
causal accuracy or broad failure detection.

## Problem and architecture

Input is a recorded highway-v0 or merge-v1 episode. Each successful prediction
contains `{failure_type, likely_cause, evidence: [t_start, t_end]}`. The goal is to
identify a failure, suggest an observational contributing factor and locate its
evidence in simulation time. This is offline simulator analysis, not a driving
controller or a perception system.

```mermaid
flowchart TD
  Logs["Simulator logs"] --> Export["Observation allow-list"]
  Export --> Rules["Threshold rules: all states"]
  Export --> Tools["Local agent: summary and state query"]
  Export --> Summary["Ablation: summary only"]
  Rules --> Validate["Output validation"]
  Tools --> Validate
  Summary --> Validate
  Validate --> Score["Offline scoring"]
  Labels["Frozen reference labels"] --> Score
```

Reference labels enter only offline scoring. The exporter removes automatic
failure labels, rewards and annotation-derived windows. Observable simulator
`crashed` and `on_road` flags remain available consistently; this makes failure
classification easier than inferring a crash from sensors.

Rules use numeric thresholds over all sanitized states. Both LLM modes receive
the same deterministic ego summary; tool mode additionally receives one selected
state interval of at most one second, including neighbouring vehicles. It has no
exclusive observations unavailable to the rules. The adapter enforces successful
calls to both `get_episode_summary` and `get_states_between`; it is not spontaneous
native function calling. Enumerated JSON schemas constrain category names and
runtime validation checks exact keys and finite, bounded evidence intervals.
Schema validity does not establish that a diagnosis is true.

## Results

Model **qwen3:4b**, Ollama **0.40.21**, Apple M2 Pro / 16 GB.
Execution **2026-12-11–12 (Asia/Seoul)**. Ten evaluation episodes, five highway
and five merge, evaluated by all three methods (30 saved runs). Ten separate
development episodes were used before the evaluation protocol was frozen.

| Method | Valid / expected | Failure macro-F1 (4) | Cause macro-F1 (6) | Evidence hits | Mean latency (s) | API USD/run |
|---|---:|---:|---:|---:|---:|---:|
| rules | 10/10 | 0.2500 | 0.1861 | 1/10 | 0.0013 | 0.0000 |
| tools | 10/10 | 0.2368 | 0.1576 | 2/10 | 52.3941 | 0.0000 |
| summary_only | 10/10 | 0.2500 | 0.0952 | 2/10 | 3.0113 | 0.0000 |

Failure macro-F1 averages over four fixed categories and cause macro-F1 over
six, with absent classes scoring zero. Thus perfect agreement on collision alone
scores 0.25, not 1.0. Failure matches are 10/10, 9/10 and 10/10; cause matches
are 5/10, 4/10 and 4/10. Evidence hit requires temporal interval IoU >= 0.5.
The tool agent did not beat rules on cause agreement or the summary-only
ablation on evidence hits. API fees were zero; electricity and hardware costs
were not measured.

See the [A3 table and confusion matrices](../reports/a3/evaluation-local-v1/README.md),
[per-run predictions](../reports/a3/evaluation-local-v1/runs.json),
[full metric results](../reports/a3/evaluation-local-v1/results.json) and
[execution metadata](../reports/a3/evaluation-local-v1/metadata.json).

## Three disagreements with the saved annotations

These are AI-assisted post-evaluation interpretations, not new independent
human adjudications. The evaluated labels and predictions remain unchanged.
Distances below are longitudinal centre separations, not bumper gaps.

| Episode | Frozen reference | Tool-agent verdict | Observations and review |
| --- | --- | --- | --- |
| 000070 | collision; longitudinal_closing | stalled; sustained_low_speed | At 4–6 s, the gap to vehicle-0001 decreases 13.364→6.906→5.002 m; both are crashed at 6 s. Minimum ego speed is 12.923 m/s, above the stalled threshold of 1 m/s for 5 s. This is a clear model failure-type error; closing is supported after lane entry. |
| 000159 | collision; ego_lane_change_conflict | collision; longitudinal_closing | At 8 s the other vehicle is in the adjacent lane, only 1.433 m ahead. Ego moves toward that lane during 8–9 s and both are crashed at 9 s. Lateral conflict is better supported than same-lane following alone, although exact contact and exclusive responsibility cannot be established. |
| 000056 | collision; uncertain | collision; longitudinal_closing | Ego returns to the slower vehicle's lane during 25–26 s; the gap decreases 13.998→9.986→5.007 m over 25–27 s. Both lane entry and closing contribute. The model's interpretation is plausible, but the primary factor remains unresolved. |

The [ten-case review](../reports/a3/evaluation-local-v1/disagreement-review.md)
separates model errors from uncertainty in the references. Seven of ten tool
runs queried only 0–1 s instead of a late event interval. This explains a
limitation of the observed retrieval behaviour, not the model's private reasoning.

## Recalculate the published numbers without inference

From a checkout containing this page and the A3 files, use Python 3.10 or newer.
No paid API, Ollama, model download or raw episode logs are needed for this
numeric check. With an existing clone, start at its repository root. Otherwise:

```bash
git clone https://github.com/peterkimpmp/aspice-ad-algorithm-lab.git
cd aspice-ad-algorithm-lab
```

Before the documentation PR merges, check out its published branch
`a4/results-slice`; after merge use a revision containing this page. Repository
access is required while the project is private.

The following command recalculates scores from committed predictions and
references and checks them against the saved A3 results. It also recomputes
means from recorded per-run accounting; it does not remeasure historical latency
or independently revalidate evidence bounds against raw observations.

```bash
PYTHONPATH=src python3 - <<'PY'
import hashlib
import json
import math
from pathlib import Path
from statistics import mean
from adlab.triage.metrics import classification, interval_iou
from adlab.triage.prediction import FAILURE_TYPES, CAUSE_TYPES

p = Path('reports/a3/evaluation-local-v1')
runs = json.loads((p / 'runs.json').read_text())
saved = json.loads((p / 'results.json').read_text())
meta = json.loads((p / 'metadata.json').read_text())
ref_file = Path('annotations/triage-v0/first-pass.jsonl')
assert hashlib.sha256(ref_file.read_bytes()).hexdigest() == meta['reference_sha256']
refs = {r['episode_id']: r for r in map(json.loads, ref_file.read_text().splitlines())}
split = json.loads(Path('annotations/triage-v0/a3-split.json').read_text())
print('method | failure F1 | cause F1 | evidence hits | seconds/run | API USD/run')
for method in ('rules', 'tools', 'summary_only'):
    selected = [r for r in runs if r['method'] == method]
    ids = [r['episode_id'] for r in selected]
    assert len(ids) == len(set(ids)) == 10
    assert set(ids) == set(split['evaluation_ids'])
    assert all(r['status'] == 'ok' for r in selected)
    scores = []
    for field, ref_key, types in (
        ('failure_type', 'focal_failure_type', FAILURE_TYPES),
        ('likely_cause', 'primary_factor', CAUSE_TYPES),
    ):
        pairs = [(refs[r['episode_id']][ref_key], r['prediction'][field]) for r in selected]
        score = classification(pairs, types)
        assert score == saved[method][field]
        scores.append(score['macro_f1'])
    hits = sum(interval_iou(
        [refs[r['episode_id']]['evidence_start_s'], refs[r['episode_id']]['evidence_end_s']],
        r['prediction']['evidence']) >= 0.5 for r in selected)
    assert hits == saved[method]['evidence']['hits']
    averages = [mean(r[k] for r in selected) for k in ('latency_s', 'cost_usd')]
    for k, value in zip(('latency_s', 'cost_usd'), averages):
        assert math.isclose(value, saved[method]['accounting'][k]['mean_known'])
    print(f'{method} | {scores[0]:.4f} | {scores[1]:.4f} | {hits}/10 | '
          f'{averages[0]:.4f} | {averages[1]:.4f}')
print('PASS: recalculated values match A3.')
PY
```

## Run fresh local inference

Fresh inference additionally requires the original simulation logs, exported
observations and the matching Ollama runtime/model. Raw logs are intentionally
not committed. The [evaluation plan](triage-evaluation-plan.md) documents export
and preparation; the [A3 report](../reports/a3/evaluation-local-v1/README.md#reproduce)
provides the locked inference/report commands. Original model digest and source
hashes are in the [protocol lock](../reports/a3/evaluation-protocol-v1.json).
Do not replace that lock to make a different runtime appear identical. If the
original inputs or runtime are unavailable, a fresh experiment is a new version,
not an exact reproduction of the recorded run. Bitwise-identical model outputs
across machines are not guaranteed.

## Limits a reviewer should know

- AI-assisted, previously exposed references and only ten evaluation cases:
  this is an exploratory comparison, not an independent accuracy benchmark.
  Collision-only coverage cannot demonstrate off-road, near-miss or stalled
  detection. Observable simulator flags further simplify classification.
- Reference windows remain provisional. A five-second predicted interval can
  contain a two-second reference interval yet score IoU 0.4 and miss the 0.5
  threshold. Evidence misses do not all mean the event was overlooked.
- Cause priorities are ambiguous when lane entry and closing overlap. A new,
  consistently adjudicated reference version is future work; no retroactive
  relabelling or tuning was performed on these evaluation outcomes.
- The small local model, enforced workflow and short query budget jointly affect
  performance; this ablation does not isolate their individual effects.
- An interruption required eight preserved checkpoints plus 22 recovered runs.
  Recorded means span two sessions and exclude warmups and unknown unsaved
  interrupted work. They are not total experiment wall time or total compute cost.
- One-second samples and simultaneous crashed flags do not prove an exact contact
  instant, collision partner or exclusive causal responsibility.

## Requirements and evidence links

No new requirement IDs are introduced by this presentation.

- [MLR-001 and MLR-002](../aspice/06-ml-requirements.md): output contract, split,
  metrics and accounting.
- [DAT-001, DAT-002 and DAT-003](../aspice/09-data-management.md): episode schema,
  taxonomy and annotation protocol; independent annotation obligations remain open.
- [SYS-002](../aspice/02-system-requirements.md): comparative triage capability.
- [Dataset and licence register](datasets-and-licenses.md): local simulator logs.
- [A3 stage evidence](../reports/a3/README.md): development and evaluation history.

A GIF is optional and is not included in this slice. Numeric evidence and
case analysis are available without an animation.
