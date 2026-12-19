# Local LLM protocol smoke checks

Model: `qwen3:4b`, Ollama on Apple M2 Pro / 16GB. Exact run dates and
artifact hashes are in [local-smoke-v7.json](local-smoke-v7.json).

| Development episode | Method | Status | Tool calls | Latency (s) | API fee (USD) |
|---|---|---|---:|---:|---:|
| episode-000006 | tools | ok | 2 | 114.16 | 0.0 |
| episode-000006 | summary_only | ok | 0 | 2.46 | 0.0 |
| episode-000009 | tools | ok | 2 | 16.43 | 0.0 |
| episode-000009 | summary_only | ok | 0 | 2.18 | 0.0 |

Both modes returned schema-valid predictions on both development episodes. Tools
mode successfully called get_episode_summary and get_states_between in each run.
This verifies execution, not correctness, macro-F1 or evidence-window hit rate.
No gold labels were supplied and the evaluation subset was not run. Earlier failed
attempts v1-v6 are documented in docs/triage-evaluation-plan.md; this table only
covers the new window-menu protocol, not all historical attempts.

The program builds a menu of adjacent observed timestamps no more than one second
apart (point windows for the last sample or gaps). All timestamps are covered;
no crash flag, cause label or reference evidence selects the menu entries.
The model chooses a window_id; the adapter maps that exact choice to t_start/end.
Unknown IDs are rejected, never replaced with a guessed interval. The underlying
tool performs its normal bounds and size checks. A valid interval can still be
irrelevant to the failure.

This is a schema-constrained required-tool workflow, not native function calling
or evidence of spontaneous tool use. Each successful tool is removed from the
available choices; final output becomes available after both succeed. The one
state query restriction limits diagnosis and must be reported in the benchmark.
Summary-only has no state access. Both modes use the same prediction schema,
1024 output-token budget per call, temperature 0, seed 11 and 32768 context.

Latencies include model calls and tools, without a matched warm-up protocol; do
not interpret their difference as a stable speed comparison. API fees are zero;
electricity/hardware are not measured. Model digest, runtime version, code/input
hashes and warm-up policy still need to be captured at batch execution time.

Reproduce from the project root (new output paths required):

```bash
PYTHONPATH=src python -m adlab.triage.ollama_local \
  --observation outputs/a3-observations-v1/episodes/episode-000006.json \
  --output outputs/a3-local-smoke-v8-highway.json
PYTHONPATH=src python -m adlab.triage.ollama_local \
  --observation outputs/a3-observations-v1/episodes/episode-000009.json \
  --output outputs/a3-local-smoke-v8-merge.json
```

Next: add a reproducible batch runner and metadata, evaluate the development
subset, then freeze settings before running the evaluation subset. The provisional
A2 references retain their existing annotation/evidence limitations.

Verification: 131 tests passed (19.77 seconds); Ruff and trace_check passed.
The merge tools run selected [0,1] and returned the same evidence interval,
although the episode ends at 7 seconds. This illustrates why protocol success
alone cannot establish useful evidence selection.
