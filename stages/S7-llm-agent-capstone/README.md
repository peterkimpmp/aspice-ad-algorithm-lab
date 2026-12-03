# S7 — Capstone: LLM agents for scenario mining and failure triage

**Skill unlocked:** `AD data agents & their evaluation`
**Effort:** 6–8 weeks (can start thinly in parallel from S4) · **Compute:** API LLM or a small open VLM on Colab · **Data:** your own S6 logs (licence-clean); public incident reports

## Why this stage

Modern driving programmes run on data flywheels: find the rare, hard cases in
huge logs, explain why the stack failed, and feed the fixes back. LLM agents
are increasingly used for exactly this — but only evaluation tells you
whether they help. This stage turns the lab's logs into a benchmark and builds
two agents on it, measured like any other ML component.

## You will be able to

- Turn a natural-language query into tool calls over tracks and scenario logs (scenario mining).
- Build a failure-triage agent with retrieval over logs and past incidents.
- Evaluate agents with execution metrics, gold labels, agreement statistics and ablations.

## Tasks

1. Atomic functions over your S6 logs (e.g. `is_cutting_in`, `min_ttc_below`), exposed as tools (an MCP server is welcome).
2. Scenario-mining agent: query → composed tool calls → time-stamped matches; score against hand-labelled matches.
3. Failure-triage agent: given a failed run, output `{failure_type, likely_cause, evidence}`; retrieve similar past failures.
4. Gold set: hand-label 100 failures; a second rater labels 30 for agreement.
5. Ablations: without retrieval, without images or plots (text only), different model sizes; cost and latency per log.
6. MLE.4 for the agents in `aspice/08-ml-test-approach.md`; self-audit (SUP.1) and `baseline-v1.0`.
7. OSS track: upstream one reusable piece (for example an agreement-metric helper or an evaluation example) to `sillok-os/sillok` from your fork.

## Gate

| Check | Pass if |
|---|---|
| Mining | precision/recall of matched time windows on the hand-labelled set |
| Triage | macro-F1 and Cohen's κ (agent vs gold; rater vs rater) with a confusion matrix |
| Ablation | the text-only and no-retrieval results are reported, whatever they show |
| Process | MLE.4 test approach filled; self-assessment for all processes; mentor review |

## ASPICE and safety evidence

MLE.4 (LLM components) · SWE.6 · SUP.1 self-audit · VAL.1 note against the `STK-` needs.

## References

- RefAV — Davidson et al., "RefAV: towards planning-centric scenario mining," arXiv:2505.20981; [code](https://github.com/CainanD/RefAV) (MIT). Its benchmark uses Argoverse 2 data — read the method, run it on your own logs.
- Yang et al., "LLM4Drive: a survey of large language models for autonomous driving," arXiv:2311.01043.
- Cui et al., "A survey on multimodal large language models for autonomous driving," WACV Workshops 2024, arXiv:2311.12320.
- Sima et al., "DriveLM: driving with graph visual question answering," ECCV 2024, arXiv:2312.14150 ([code](https://github.com/OpenDriveLab/DriveLM), Apache-2.0).
- Xie et al., "Are VLMs ready for autonomous driving? An empirical study from the reliability, data, and metric perspectives," arXiv:2501.04003 — why text-only ablations matter.

## Retrospective (fill at close)
