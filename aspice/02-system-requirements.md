# System requirements (SYS.2)

<!-- S1. Derive from STK- needs and SG- safety goals. Every SYS item needs
     "Derived from:" and a planned verification measure. -->

### SYS-001 — Record every closed-loop simulation run

Derived from: STK-001

The lab shall provide a single command to execute highway and merge
episodes using a documented simple policy and record every run,
including successful and failed episodes, under git-ignored outputs/.

For each episode, the lab shall record the initial state, one record
per environment step, and one episode summary. Records shall follow
DAT-001 and include the context needed to investigate failures.
Summaries shall classify failures according to DAT-002.

The lab shall record the environment configuration, episode and policy
seeds, software versions, and code revision needed for replay.
Reproducibility shall be verified within the same software environment.

Planned verification:

- Run a collection containing both highway and merge episodes.
- Check that every episode has an initial state and exactly one summary,
  and that step records match the executed environment steps.
- Replay selected episodes with the recorded configuration and seeds;
  compare actions, vehicle states, termination flags, and failure labels,
  excluding wall-clock timestamps and output paths.
- Report total episodes and failed episodes by type, with at least
  20 distinct failed episodes in the acceptance collection.

### SYS-002 — Compare failure-triage methods on recorded runs

Derived from: STK-001

The lab shall compare a threshold-only rule baseline, an LLM using at least
two distinct observation tools per run, and a summary-only LLM ablation.
All methods shall use the same evaluation episodes and taxonomy, with
reference annotations unavailable during inference. Report classification,
evidence-window alignment, cost, latency, and failed runs reproducibly.

Planned verification: validate outputs and data separation, test metric edge
cases, inspect tool-call traces, and regenerate a results table recording
model/version, execution date, input hashes and configuration.
