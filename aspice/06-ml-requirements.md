# ML requirements and ML data requirements (MLE.1)

<!-- S4. MLR- items: what the model must achieve (e.g. recall for cars within
     40 m >= 0.85 in daylight), latency and resource limits.
     DAT- items: data characteristics and expected distributions over the ODD
     (weather, time of day, road type, object classes). Both derive from SYS-. -->

### MLR-001 — Validated failure-triage output

Derived from: SYS-002

Each successful prediction shall contain exactly failure_type, likely_cause,
and evidence. failure_type shall be one of collision, off_road, near_miss,
stalled (DAT-002). likely_cause shall be one of the six observational factor
categories in docs/triage-labelling-guide.md, including uncertain.
evidence shall be two finite numeric simulation times [start, end], satisfying
0 <= start <= end <= episode duration. Booleans are not numeric times.
Reject missing/extra keys, duplicate JSON keys, non-JSON text, and non-finite numbers.

Use the A2 focal-event policy: first recorded collision if any; otherwise the
earliest recorded qualifying failure, ties off_road, near_miss, stalled.
The initial experiment evaluates failed episodes only. A run with no supported
failure shall be recorded as an abstention outside the prediction schema, not
assigned an invented failure type. Schema errors and tool-protocol errors are
also recorded outside that schema; no prediction may be silently discarded.
Allow at most one output-repair request; include every attempt in cost/latency.

Verification: marked schema boundary tests. Focal selection, repair budget,
abstention and tool-protocol tests remain planned until runners are implemented.

### MLR-002 — Reproducible comparison metrics and data split

Derived from: SYS-002

Freeze an episode-ID split and reference hashes before tuning. No episode may
appear in both development and evaluation subsets. The current 20 previously
inspected provisional references are exploratory: use 10 for development and
10 for provisional evaluation, each with five highway and five merge episodes.
Do not describe this as an unseen gold test set. Keep AI re-review labels out
of tuning and inference. Additional independently reviewed episodes are needed
for a stronger final evaluation.

Report macro-F1 over all four fixed failure types (zero undefined per-class F1),
per-class support/F1, and a confusion matrix with reference rows and prediction
columns plus an invalid/abstention column. Include missing/invalid predictions
as false negatives. Also report supported-class macro-F1, explicitly secondary,
because all current reference failure labels are collision. Report factor
macro-F1 separately over the six fixed factor categories and its confusion matrix.

Evidence hit rate shall be the fraction of reference-evaluable runs with
temporal intersection-over-union >= 0.5. Identical point intervals have IoU 1;
other zero-overlap intervals have IoU 0. Invalid/missing predictions count as
misses. Missing reference windows are excluded with IDs and denominators.
Reference-window verification remains pending, so current hit rates are provisional.

For all three methods report per-run and aggregate wall-clock latency, model
tokens and cost in USD. Include failed attempts and tool time; rule API cost is
zero (not a claim of zero compute cost). Missing usage/pricing means unknown
cost, never zero. Record model ID, execution date/timezone, price source/date,
prompt/tool versions, thresholds, split/reference hashes and reproduction command.

Verification: marked split integrity/reproducibility tests initially; marked
metric, invalid-output and usage-accounting tests planned before reporting results.
Trace links alone do not establish full requirement completion.
