# S5 — Prediction and end-to-end literacy

**Skill unlocked:** `motion-forecasting` · `ML training approach`
**Effort:** 5–6 weeks · **Compute:** laptop CPU (small models) · **Data:** logs from your own S2/S6 runs by default; nuScenes prediction splits only after a sign-off

## Why this stage

Planning is only as good as the forecast of what others will do. Training a
small forecaster end to end teaches MLE.2/MLE.3 properly. Reading — not
training — the end-to-end stacks (UniAD, VAD, TransFuser) shows where the
field is going, and the open-loop vs closed-loop debate shows why metrics
can mislead.

## You will be able to

- Build constant-velocity, physics-based and small learned forecasters.
- Evaluate with minADE/minFDE and miss rate, honestly against baselines.
- Explain end-to-end driving and the limits of open-loop L2 metrics.

## Tasks

1. `aspice/07-ml-architecture-and-training.md`: architecture, hyper-parameter ranges, entry/exit criteria; model card.
2. Baselines: constant velocity and a physics model.
3. A small LSTM or Transformer forecaster; same splits, same metrics.
4. One-page critique: why open-loop L2 can reward the wrong planner.

## Gate

| Check | Pass if |
|---|---|
| Forecasting | minADE₅, minFDE₅, MR@2 m for all models on the same split |
| Honesty | the learned model's gain over constant velocity stated with variance across seeds |
| ML process | model card + training log; test split frozen before training |
| Self-assessment | MLE.2, MLE.3 ≥ 3 |

## ASPICE evidence

MLE.2, MLE.3, MLE.4.

## References

- [trajdata](https://github.com/NVlabs/trajdata) (Apache-2.0). Read-only: [UniAD](https://github.com/OpenDriveLab/UniAD) (Apache-2.0), VAD, TransFuser.
- Chen et al., "End-to-end autonomous driving: challenges and frontiers," IEEE TPAMI 2024, doi:10.1109/TPAMI.2024.3435937 (arXiv:2306.16927).
- Dauner et al., "Parting with misconceptions about learning-based vehicle motion planning," CoRL 2023, arXiv:2306.07962.

## Retrospective (fill at close)
