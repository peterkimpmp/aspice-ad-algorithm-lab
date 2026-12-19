# A3 / issue #11 evaluation plan

Status: local Ollama adapter, rules/tools/summary-only development comparison
and an AI-assisted review of four cause disagreements are complete. Evaluation subset execution is complete with documented interruption recovery;
final review and acceptance remain pending. References are provisional;
see reports/a3/development-local-v1/disagreement-review.md for unresolved cases.
Branch a3/triage-evaluation is based on A2 PR #24. It includes that unmerged
work; keep A3 changes separate and resolve the PR base after A2 review.

## Questions before implementation

1. Prevent invented types with enumerated output fields and strict runtime
   validation (MLR-001); instructions alone are insufficient. Failed validation
   after one repair remains an explicit failed run in evaluation.
2. Rules and the tool agent can access the same allowed world-state data.
   Rules use fixed numeric/boolean thresholds; the agent selects additional
   time intervals through tools. The summary-only ablation receives exactly the
   same deterministic summary as the tool agent, but no tools. Inspect class
   and factor confusion matrices to describe observed differences, not assumed
   reasoning superiority. Current collision-only references limit this analysis.
3. For disagreements inspect source states, preserve the evaluated labels and
   predictions, and record a separate adjudication: reference error, prediction
   error or unresolved. Agreement with a provisional label is not proof of truth.

## Input contract and tool design

Build a separate observation export with a recursive allow-list. Read only
episode_start and step records; never expose episode_summary, failure_labels,
failure_config, min_ttc_s, ttc_target_id, reward, reference factors/rationales,
confidence or annotation-selected windows. Recompute TTC from allowed states.

Allowed context: episode_id, env_id; per-state step_index, time_s, action_name;
ego/neighbour entity_id, position_m, velocity_mps, speed_mps, heading_rad,
length_m, width_m, lane_index, on_road, crashed; road-object entity_id,
object_type, position_m, heading_rad, length_m, width_m.
Include crashed/on_road as observable simulator flags consistently for all
methods. This makes collision/off-road classification comparatively direct;
report that limitation rather than interpreting it as perception capability.
Agent tools must only read the export, not repository files or raw log directories.

- get_episode_summary: deterministic fixed summary of allowed observations,
  including duration, speed range, first/last ego state and actual lane changes;
  no automatic diagnosis or human-selected event times.
- get_states_between: inclusive bounded time query returning allowed states.

The tool agent must successfully call both distinct tools before its final
prediction. Log tool names, arguments, outcomes and timing. Use the same model,
generation settings and output schema for the ablation, with a common final
output token budget. Predeclare call/query limits before evaluation.

## Split and tuning

Use annotations/triage-v0/first-pass.jsonl as provisional reference version.
Rank IDs within each environment by SHA-256 of seed:episode_id, seed 11;
first five development, remaining five evaluation. The split generator rejects
duplicates, unknown environments and counts other than ten per environment.
Save source hash and selected IDs in annotations/triage-v0/a3-split.json.
All 20 cases were previously inspected; this split prevents future tuning overlap
but cannot undo prior exposure. Freeze prompts/thresholds before evaluation.
Do not tune on the ten evaluation results or use A2 re-review responses as examples.

## Metrics and artifacts

Follow MLR-002, including four-class macro-F1 and supported-class macro-F1.
A collision-only predictor could score 1.0 on supported-class F1 while scoring
0.25 on fixed-four-class macro-F1. Neither demonstrates unseen-class capability.
Use interval IoU >= 0.5 rather than any overlap so an entire-episode window
does not automatically count as a hit. Publish the threshold before running.

Store raw model responses, sanitized inputs and traces under ignored outputs/.
Commit aggregate results, configuration and the exact regeneration command.
The final table will include rules, tools agent and summary-only ablation;
do not fill model metrics with mocked outputs. Live model/provider and pricing
must be selected before a paid benchmark is run.

## Implementation order

1. Output validator and frozen split, with requirement-tagged tests.
2. Observation export, tool interface and leakage tests.
3. Threshold baseline and evaluation metrics, including failure accounting.
4. Model adapter, two-tool protocol and summary-only ablation.
5. Live runs, results table, disagreement review and PR evidence.

## Observation export and tools: implementation evidence

From this checkout, use PYTHONPATH=src so a shared virtual environment does not
accidentally import an editable installation from another checkout:

```bash
PYTHONPATH=src python -m adlab.triage.export \
  --source /path/to/outputs/triage-acceptance-01 \
  --split annotations/triage-v0/a3-split.json \
  --output outputs/a3-observations-v1
```

Use a new output directory for each export; existing directories are not
overwritten. The exporter checks all sources before writing, requires one
complete summary, and discards that summary from the observation payload.
Raw logs and exports stay git-ignored. Offline manifest hashes must not be
passed as tool context. Only one episodes/episode-ID.json object is bound
to EpisodeTools per run; the class has no file access or annotation lookup.

get_episode_summary returns duration, state count, speed range, initial/final
ego and lane-index transitions with positions. A topology transition alone
does not prove a lateral lane change; inspect the returned positions.
get_states_between returns inclusive sampled states, including an empty list
when no sample lies in the interval. Default limits are 64 states and 60 seconds
per query. Exceeding either limit raises an error without silent truncation.
The later runner must set a total call budget and log calls; these tools alone
do not yet enforce the two-tool agent protocol or inference isolation.

Validation: all 20 existing source hashes matched the first-pass references;
export hashes and both tool calls were checked for each episode. This verifies
source identity and tool operation, not the correctness of the reference labels.
Full suite passed 85 tests; focused observation tests passed 14 tests after
the final adjacent-state iteration change. Ruff and strict trace check passed.
Leakage tests inject labels and unknown fields at record, ego, neighbour and
road-object levels, and verify exports and both tool responses remain unchanged.
Allowed scalar/vector types are checked so nested annotation objects cannot
pass through an allowed field. These controls address structured-field leakage;
they are not a general sandbox against arbitrary malicious text in source strings.

## Agent protocol: offline implementation

`src/adlab/triage/agent.py` accepts an in-memory observation and an injected
`Model.complete` adapter. It never loads references or repository paths. Modes
are `tools` and `summary_only`; both receive the identical deterministic initial
summary and common 1,024-token output cap. The tools mode additionally requires
successful model-requested calls to both distinct tools before accepting JSON.
The initial summary supplied by the harness does not count as a model tool call.

Default budgets: 8 model calls, 6 attempted tool calls, one final-answer repair,
64 states and 60 simulation seconds per state query. Rejected tool calls count
toward the budget. Only the two named read-only tools are dispatched; arbitrary
file paths, shell commands and extra arguments are rejected. These are protocol
limits, not an operating-system sandbox. Budgets are recorded with each result.

Results retain final status, validated prediction, model/tool traces, total
latency, token usage and API cost. Failed or unknown-billing requests make totals
unknown rather than zero; earlier known amounts remain in the per-call trace.
Adapter exceptions retain only their type to avoid exposing credentials in
provider error strings. Traces contain final text and tool operations, not
private reasoning. Persist traces only under ignored outputs/ when a batch
runner is added. No model benchmark results were generated by scripted tests.

A live adapter must normalize responses to Reply, disable hidden retries, enforce
request timeouts and report usage/cost (None if unknown). Provider, model,
generation settings and dated pricing must be recorded for each experiment.
The local adapter is described below; a batch CLI is still pending.
The model-call limit alone does not impose a wall-clock timeout on an adapter.

Offline protocol verification:

```bash
python -m pytest -q tests/test_triage_agent.py
```

Tests cover successful distinct tools, identical ablation summary/budget,
invalid JSON repair, missing/repeated/failed tool calls, rejected arbitrary tools,
call budgets, transport failures and unknown cost/usage accounting.

## Local-only development smoke test (2026-12-10)

User budget: no paid API calls. Initial hardware: Apple M2 Pro, 16GB.
Candidate: Ollama qwen3:4b (official listing: 2.5GB Q4_K_M, Apache-2.0,
tool support). Model-file size is not runtime memory usage. Smoke-test latency has been measured below; benchmark quality remains unmeasured. Sources: https://ollama.com/library/qwen3:4b and
https://docs.ollama.com/api/chat .

The adapter in ollama_local.py uses only 127.0.0.1:11434, a fixed model name,
no proxy/redirect handling or retries, a 180-second socket timeout, a downloaded
model/tool-capability preflight, thinking disabled, temperature 0, seed 11,
32K context and the common output budget. A conservative 48KB serialized input
cap rejects oversized requests rather than trimming evidence. It does not
replace tokenizer-based context verification for the later full benchmark.
Returned thinking fields are never saved. API fee is zero for successful local
requests; failed-run accounting retains the harness's unknown-total behavior.
Hardware/electricity costs are not measured. No installation or model download
is performed by the adapter. Live development smoke tests have now occurred.

Install and open Ollama from https://ollama.com/download/mac, then download:

```bash
ollama pull qwen3:4b
```

From this checkout, use a development episode for the two-mode smoke test:

```bash
PYTHONPATH=src python -m adlab.triage.ollama_local \
  --observation outputs/a3-observations-v1/episodes/episode-000006.json \
  --output outputs/a3-local-smoke-v7.json
```

Use a new output filename each time. This tests protocol operation, not accuracy;
no references are supplied and no benchmark table is populated. Before the full
comparison, add model digest/version, input/prompt/code hashes, matched warm-up
policy and batch evaluation metadata. The rules and gold references are unchanged.


### Local protocol debugging (2026-12-10)

Only development episode-000006 was used. No evaluation cases or gold judgments
were used to adjust the protocol. Original failed artifacts remain in ignored
outputs/a3-local-smoke-v1.json through v5.json.

- v1: both modes failed final validation. Responses exhausted the 1024-token cap
  with prose, with no tool calls, despite think=false.
- A simple JSON request also exhausted its output budget. A temporary derived
  template did not solve this; that diagnostic model was removed.
- v2: JSON-schema constraints fixed summary-only output, but tools mode attempted
  a premature final response twice.
- v3: requiring a tool action before the final response exposed repeated summary
  calls and input-budget exhaustion.
- v4/v5: a required-tool workflow executed both tools, but oversized state results
  exceeded the input cap. v5 correctly rejected an over-wide interval before
  executing the model's smaller follow-up request.

The current local adapter uses schema-constrained JSON actions, **not native
Ollama function calls**. Before both tools succeed, the schema permits only tools
that have not succeeded. The model chooses their order and the state-query
arguments. After both succeed, only the final prediction schema is available.
Thus two-tool coverage is enforced by the workflow and must not be presented as
spontaneous tool-use ability. Successful tools cannot be revisited in this smoke
protocol. Summary-only uses the same final schema and model settings without any
tool actions. Both modes retain the common harness call/output budgets.

The local smoke runner limits state windows to 1 second, uses num_ctx=32768 and
rejects serialized requests over 48000 bytes. Oversized queries return an error;
they are never silently truncated. These are development settings, not a frozen
benchmark protocol. State windows selected by the model may miss the relevant
event; valid JSON does not imply correct diagnosis or evidence.

Truncated responses cannot execute tools or become valid predictions. Usage is
still retained and the harness allows its usual single final-output repair.
The wider context may increase local memory usage. API fees remain zero; hardware
and electricity costs are outside this measurement.

Historical v6 outcome: summary_only returned schema-valid JSON; tools exhausted its
six-tool budget. The model repeatedly requested [0,32] despite five errors
stating the 1-second maximum, so only get_episode_summary succeeded. This is an
unresolved model/protocol interaction, not a successful two-tool agent. No full
batch should be reported from this smoke test. Further development must test
whether the model can adapt query arguments, without increasing retry budgets
until a favorable result appears. All six artifacts remain available locally.

Verification after these changes: 127 tests passed (18.43 seconds).


### Window-menu protocol v2

The adapter now enumerates adjacent timestamps up to one second apart, including
point windows for gaps and the last state. All choices are based only on observed
timestamps, never gold labels or crash flags. The model selects window_id via an
enum; the adapter maps it exactly to the underlying get_states_between arguments.
Invalid IDs trigger the bounded repair path instead of an invented replacement.
Successful required tools remain unavailable for repeat calls. This restriction
and the single selected state window must be disclosed in later comparisons.

Both highway development episode-000006 and merge development episode-000009
completed both modes successfully. Detailed timings, limitations and reproducible
commands: reports/a3/local-smoke-v7.md. These are protocol checks, not accuracy
measurements or completion of issue #11. Prior failures remain preserved.


## Development batch comparison

`python -m adlab.triage.run_local` defaults to development IDs and
checkpoints every rules/tools/summary-only result to runs.jsonl. It refuses an
existing output directory. Partial runs are retained without automatic resume or
whole-run retries. The reference file hash is verified before inference, but
reference JSON is parsed only after all predictions finish. Duplicate IDs,
overlapping splits, mismatched observations and unsanitized data are rejected.

The batch records installed model digest, Ollama version, code/input/split/reference
hashes, Python/platform, git state and fixed settings before inference. One neutral
JSON request warms the model before the batch; its usage is stored separately.
Tools and summary-only run in alternating order across episodes. This reduces
order imbalance but does not eliminate prompt-cache or input-length effects on
latency. Hardware and electricity costs remain outside the API-fee measurement.
The fixed rules run on each same observation; both LLM modes retain the smoke
protocol settings without tuning during the batch. Evaluation data stays unopened.

`python tools/report_triage_comparison.py --source <batch-dir> --output <new-report-dir>`
renders results, confusion matrices and per-run comparisons from saved predictions.
The report retains invalid runs and per-metric missing-reference exclusions. Cause
and evidence disagreements require review; matching the provisional AI-assisted
reference is not proof of correctness. Final evaluation remains a separate step.


## Frozen evaluation protocol v1 (2026-12-11)

Evaluation preparation is complete; no evaluation inference has run yet.
`reports/a3/evaluation-protocol-v1.json` records the installed local model digest,
Ollama version, reference/split hashes and all triage Python source hashes.
The source hashes pin prompts, generation/tool budgets, rule thresholds, scoring
and output validation. The file is created exclusively (no overwrite).
The runner validates this snapshot before opening evaluation observations or
performing warm-up/inference. A changed protocol fails instead of silently
refreshing the lock. This is a reproducibility check, not a security boundary.
The snapshot preserves the current working source identity, including uncommitted
code; a reviewed commit is still needed for final PR provenance.

No thresholds, prompts or reference windows were tuned after the development
review. The evaluated reference remains the original provisional first pass.
The separate rationale correction for episode-000028 does not change that file.
All 20 reference cases have prior exposure; evaluation is a fixed split comparison,
not an independent blind benchmark. A2 evidence review limitations remain.

The completed freeze command (metadata only; no model inference or episode reads):

```bash
PYTHONPATH=src python tools/freeze_triage_protocol.py \
  --split annotations/triage-v0/a3-split.json \
  --references annotations/triage-v0/first-pass.jsonl \
  --output reports/a3/evaluation-protocol-v1.json
```

Next run, from the repository root with Ollama running and the venv active:

```bash
PYTHONPATH=src python -m adlab.triage.run_local \
  --observations outputs/a3-observations-v1/episodes \
  --split annotations/triage-v0/a3-split.json \
  --references annotations/triage-v0/first-pass.jsonl \
  --subset evaluation \
  --protocol-lock reports/a3/evaluation-protocol-v1.json \
  --output outputs/a3-evaluation-local-v1
python tools/report_triage_comparison.py \
  --source outputs/a3-evaluation-local-v1 \
  --output reports/a3/evaluation-local-v1
```

Keep failed runs and original output directories. Do not repeat evaluation to
select a favorable result. The report includes subset identity and all existing
metric limitations. Model API fees remain zero; electricity is not measured.


## Interrupted evaluation recovery (2026-12-12)

The first evaluation stopped after eight durable checkpoints when the execution
environment disconnected. The user confirmed no original batch process remained.
The original `outputs/a3-evaluation-local-v1` is preserved. Explicit recovery
uses `tools/resume_triage_evaluation.py` and a new directory; it verifies the
original lock, model/runtime, all source/input hashes and exact checkpoint order
before copying the completed prefix byte-for-byte. Existing error rows are also
preserved, never retried to improve scores. Frozen inference modules are unchanged.
Only the missing scheduled suffix runs, with the original alternating method order.

A second neutral warmup is excluded from metrics. An uncheckpointed attempt at
the interruption boundary may have started; its outcome, token use and elapsed
time are unknown. Recovery-session and original-session latency are combined for
completed runs, so report the interruption and do not present aggregate latency
as uninterrupted end-to-end runtime. This is an explicit exception to the original
no-resume protocol for infrastructure recovery, not a model-quality retry.

```bash
PYTHONPATH=src python tools/resume_triage_evaluation.py --source outputs/a3-evaluation-local-v1 --output outputs/a3-evaluation-local-v1-recovered --observations outputs/a3-observations-v1/episodes --split annotations/triage-v0/a3-split.json --references annotations/triage-v0/first-pass.jsonl --protocol-lock reports/a3/evaluation-protocol-v1.json
```

Do not repeat this command while recovery is active or reuse an existing output
directory. Completed checkpoints and recovery metadata are retained on failure.


## Evaluation outcome (2026-12-12)

The recovered run completed 30/30 method/episode pairs. See
`reports/a3/evaluation-local-v1/README.md` for metrics, confusion matrices,
recovery limitations and exact commands. Predictions and frozen references were
not changed after scoring. Remaining work: inspect evaluation disagreements as
post-evaluation analysis (no tuning), consolidate PR evidence and obtain review.
