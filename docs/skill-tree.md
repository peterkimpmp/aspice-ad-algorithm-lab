# Skill tree — how skills are granted

> **Point** — a skill is *granted* only when its stage gate passes in review.
> The gate is a measured result plus process evidence, never "I read about it".

```mermaid
flowchart LR
  S0[S0 Foundations<br/>vehicle-kinematics] --> S1[S1 Estimation<br/>state-estimation]
  S1 --> S2[S2 Planning<br/>motion-planning]
  S2 --> S3[S3 Control<br/>vehicle-control]
  S1 --> S4[S4 Perception<br/>perception-evaluation]
  S4 --> S5[S5 Prediction<br/>motion-forecasting]
  S3 --> S6[S6 Closed loop<br/>scenario-based testing]
  S5 --> S6
  S6 --> S7[S7 Capstone<br/>AD data agents]
  S4 -. thin parallel track .-> S7
```

## Stages

| Stage | Skill granted | Algorithms and tools | ASPICE / safety focus | Gate metric (examples) | Weeks* |
|---|---|---|---|---|---|
| [S0](../stages/S0-foundations/README.md) | vehicle-kinematics · PR workflow | bicycle model, SE(2)/SE(3) frames | SUP.8, SUP.9/10, MAN.3, SWE.3/4 | radius error < 1 %, frame round trip < 1e-9 | 2–3 |
| [S1](../stages/S1-state-estimation/README.md) | state-estimation · requirements-first | KF, EKF, UKF, particle filter, GNSS+IMU | SYS.1, SYS.2, SWE.1 · HARA-lite | RMSE vs target, NEES in 95 % band ≥ 90 % | 3–4 |
| [S2](../stages/S2-planning/README.md) | motion-planning · architecture | A*/Hybrid A*, Frenet lattice, IDM/MOBIL | SYS.3, SWE.2, ADRs | collision rate over 100 seeds vs baseline | 4 |
| [S3](../stages/S3-control/README.md) | vehicle-control · integration verification | pure pursuit, Stanley, LQR, MPC | SWE.3–5, SUP.9 | RMS cross-track error at 3 speeds | 3 |
| [S4](../stages/S4-perception/README.md) | perception-evaluation · ML data | 3D detection inference, KF+Hungarian tracking, label QA | MLE.1, MLE.4, SUP.11 · SOTIF TCs | mAP/AMOTA per slice, label-flag precision | 5–6 |
| [S5](../stages/S5-prediction-e2e/README.md) | motion-forecasting · training approach | CV/physics baselines, LSTM/Transformer, E2E literacy | MLE.2, MLE.3 | minADE₅/minFDE₅/MR vs constant velocity | 5–6 |
| [S6](../stages/S6-closed-loop-scenarios/README.md) | scenario-based testing · assurance | closed-loop campaigns, parametrised scenarios | SWE.6, SYS.4/5 · ISO 34502, UL 4600 | route completion, collisions/100 km, min TTC | 4–5 |
| [S7](../stages/S7-llm-agent-capstone/README.md) | AD data agents & evaluation | scenario-mining and triage agents, RAG, tool calling | MLE.4 for LLM parts, SUP.1, VAL.1 | mining P/R, triage macro-F1 + Cohen's κ, ablations | 6–8 |

\* At about 10 hours a week; 32–39 weeks in total. S7 may start thinly once S4
is under way, because its data comes from your own logs.

## Granting a skill

1. All gate checks in the stage README pass, with numbers in the stage
   retrospective.
2. Self-assessment rows for the stage's processes are filled.
3. The mentor reviews the closing PR, adds the mentor scores, and tags
   `baseline-sN`.
4. The skill is ticked in the README status table and the next stage's
   milestone opens.

A gate can be passed with a *documented* shortfall if the cause is understood
and filed as a Problem issue — understanding a failure counts; hiding it does
not.
