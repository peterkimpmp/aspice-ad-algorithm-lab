# S4 — Perception: detection inference, tracking, label QA

**Skill unlocked:** `perception-evaluation` · `ML requirements & data management`
**Effort:** 5–6 weeks · **Compute:** Colab GPU for inference only · **Data:** ZOD (CC BY-SA 4.0) by default; nuScenes mini only after a sign-off (see `docs/datasets-and-licenses.md`)

## Why this stage

Training a 3D detector is out of budget, but *evaluating* one is the daily
work of a perception or data engineer: run a pretrained model, build a tracker
on top (reusing the S1 filter), measure it properly, and find the labels and
slices where it fails. This is also where the ML half of ASPICE (MLE, SUP.11)
and SOTIF triggering conditions come in.

## You will be able to

- Run a pretrained 3D detector and compute detection and tracking metrics.
- Build tracking-by-detection with your S1 Kalman filter and Hungarian matching.
- Write ML requirements, ML data requirements and a test approach per ODD slice.
- Flag likely label errors and measure how often your flags are right.

## Tasks

1. `aspice/06-ml-requirements.md` (MLR-, DAT-) and `aspice/09-data-management.md` (SUP.11).
2. `aspice/safety/triggering-conditions.md`: 5–10 `TC-` items (night, rain, glare, occlusion, unusual objects).
3. Detector inference (e.g. an OpenPCDet or devkit baseline) on the chosen data; store metrics, not data.
4. Tracker: S1 KF + Hungarian; report AMOTA and ID switches.
5. Label QA: flag suspicious boxes; hand-check 50 flags and report precision.
6. `aspice/08-ml-test-approach.md`: metrics per slice; prove the test split never touched tuning.

## Gate

| Check | Pass if |
|---|---|
| Detection | mAP (and NDS if on nuScenes) reported overall and per `TC-` slice |
| Tracking | AMOTA and ID switches reported; tracker reuses the S1 filter |
| Label QA | precision of flags on 50 hand-checked boxes, with examples |
| Licence | data source recorded; nothing raw committed |
| Self-assessment | MLE.1, MLE.4, SUP.11 ≥ 3 |

## ASPICE and safety evidence

MLE.1, MLE.2 (first pass), MLE.4 · SUP.11 · ISO 21448 triggering conditions ·
ISO/PAS 8800 dataset lifecycle (read the overview).

## References

- [nuscenes-devkit](https://github.com/nutonomy/nuscenes-devkit) (Apache-2.0) · [OpenPCDet](https://github.com/open-mmlab/OpenPCDet) (Apache-2.0) · [ZOD](https://github.com/zenseact/zod) (devkit MIT, data CC BY-SA 4.0).
- Caesar et al., "nuScenes: a multimodal dataset for autonomous driving," CVPR 2020, arXiv:1903.11027.
- Yin et al., "Center-based 3D object detection and tracking" (CenterPoint), CVPR 2021, arXiv:2006.11275.
- Alibeigi et al., "Zenseact Open Dataset: a large-scale and diverse multimodal dataset for autonomous driving," ICCV 2023, arXiv:2305.02008.
- Note: AB3DMOT is a common tracking baseline but its licence is academic non-commercial — read only.

## Retrospective (fill at close)
