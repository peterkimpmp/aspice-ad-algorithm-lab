# ASPICE AD Algorithm Lab

**A staged R&D lab for autonomous-driving algorithms, built the way automotive
software is built: requirement first, measured, traced and reviewed.**

- Eight stages take one engineer from the vehicle model to LLM agents that
  mine driving scenarios and triage failures.
- Every stage produces working code *and* Automotive SPICE 4.1 evidence
  (requirements, architecture, verification, ML data management).
- Each skill is granted only when its stage gate passes: a measured result,
  process evidence and a mentor review.
- The default path runs on a laptop with licence-clean data.

```mermaid
flowchart LR
  S0[S0 Vehicle model] --> S1[S1 Estimation] --> S2[S2 Planning] --> S3[S3 Control]
  S1 --> S4[S4 Perception] --> S5[S5 Prediction]
  S3 --> S6[S6 Closed-loop scenarios]
  S5 --> S6 --> S7[S7 LLM agents]
```

| Looking for | Go to |
|---|---|
| The stages, skills and gates | [docs/skill-tree.md](docs/skill-tree.md) |
| How ASPICE and the safety standards fit in | [docs/aspice-lite.md](docs/aspice-lite.md) |
| What data may be used | [docs/datasets-and-licenses.md](docs/datasets-and-licenses.md) |
| How to contribute a change | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Papers and venues | [docs/reading-list.md](docs/reading-list.md) |
| The backlog: epics, missions, labels | [docs/backlog.md](docs/backlog.md) · [board](https://github.com/users/peterkimpmp/projects/3) |

## Results

A local failure-triage comparison evaluated threshold rules, a `qwen3:4b` tool
agent and a summary-only ablation on ten provisional, AI-assisted reference
episodes (2026-12-11–12). Cause agreement was **5/10, 4/10 and 4/10**;
evidence-window hits were **1/10, 2/10 and 2/10**, respectively. The tool agent
did not outperform rules on cause agreement. All failure references are collision;
these results do not establish general failure-detection accuracy.

See the [failure-triage slice](docs/failure-triage-slice.md) for the architecture,
full results table, three disagreements, limitations and a command to recalculate
the published numbers from committed files without running a model.

## Status

| Stage | Skill granted | Status | Baseline |
|---|---|---|---|
| [S0 Foundations](stages/S0-foundations/README.md) | vehicle-kinematics · PR workflow | ▶ next | — |
| [S1 State estimation](stages/S1-state-estimation/README.md) | state-estimation · requirements-first | locked | — |
| [S2 Planning](stages/S2-planning/README.md) | motion-planning · architecture | locked | — |
| [S3 Control](stages/S3-control/README.md) | vehicle-control · integration verification | locked | — |
| [S4 Perception](stages/S4-perception/README.md) | perception-evaluation · ML data | locked | — |
| [S5 Prediction & E2E](stages/S5-prediction-e2e/README.md) | motion-forecasting · training approach | locked | — |
| [S6 Closed-loop scenarios](stages/S6-closed-loop-scenarios/README.md) | scenario-based testing · assurance | locked | — |
| [S7 LLM agent capstone](stages/S7-llm-agent-capstone/README.md) | AD data agents & evaluation | locked | — |

## Epics (short missions)

Three product goals run alongside the stages and feed one another: campaigns
produce logs, triage explains failures, and the spec agent traces them back to
requirements. See [docs/backlog.md](docs/backlog.md).

| Epic | Question it answers | MVP mission | Status |
|---|---|---|---|
| [A · Failure-triage agent](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/6) | Why did this run fail, and can an agent say so as well as a person? | M1 · 9 Dec 2026 | ▶ next |
| [B · Virtual validation](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/7) | Does a change make any scenario family worse? | M2 · 10 Jan 2027 | planned |
| [C · Spec-grounded agent](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/8) | Which requirement covers this, and can every sentence be checked? | M3 · 31 Jan 2027 | planned |

## Week 0 — start here

1. Accept the repository invitation; clone; `python -m venv .venv && source .venv/bin/activate`.
2. `pip install -e ".[dev,s0]"` then `pytest -q` and `python tools/trace_check.py` — both should pass.
3. Check `git config user.email` is linked to your GitHub account (otherwise your commits will not show on your profile).
4. Read [docs/skill-tree.md](docs/skill-tree.md) and the [S0 README](stages/S0-foundations/README.md); fill `aspice/00-project-plan.md`.
5. Open the [board](https://github.com/users/peterkimpmp/projects/3), take issue #1, then the M1 features (#9–#12), one PR each.

## Repository map

```text
aspice/        work products of the lab feature (plan, requirements, architecture, ML, safety)
stages/S0–S7/  one README per stage: goals, tasks, gate, evidence, references
src/adlab/     the code, one sub-package per stage
tests/         unit, integration and qualification tests, tagged with requirement IDs
tools/         trace_check.py — bidirectional traceability check used in CI
progress/      weekly four-line reports
docs/          skill tree, ASPICE-lite guide, data licences, reading list
```

## Principles

- **Requirement first.** From S1, write the requirement and its test before the code.
- **Evidence over claims.** A number with a method beats an adjective.
- **Honest metrics.** Report baselines, variance and failed ablations.
- **Licence-clean.** Raw data never enters Git; non-commercial data needs a recorded sign-off.

## OSS track

Alongside the lab, contribute to [sillok-os/sillok](https://github.com/sillok-os/sillok)
(Apache-2.0) from a fork: a first issue or docs PR in S0, and one reusable
evaluation piece from S7.

## Mentoring

Run by ProjectResearch as a mentored R&D programme. The mentor reviews PRs
within 48 hours and signs off stage gates.

## Licence

Code and documents: [Apache-2.0](LICENSE). Datasets and third-party code keep
their own licences — see [docs/datasets-and-licenses.md](docs/datasets-and-licenses.md).
