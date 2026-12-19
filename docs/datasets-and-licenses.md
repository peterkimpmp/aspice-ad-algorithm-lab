# Datasets, simulators and licences

> **Rule** — this repository is owned by a company and will become public.
> The default path uses only **licence-clean** data: synthetic data, our own
> simulator logs, and datasets whose licence allows commercial use. A
> non-commercial (NC) dataset may be used only after the mentor records a
> sign-off row in the register below. Raw data never goes into Git.

## Default path (licence-clean)

| Stage   | Source                                                         | Licence                                        | Compute                                 | Notes                                                                                             |
| ------- | -------------------------------------------------------------- | ---------------------------------------------- | --------------------------------------- | ------------------------------------------------------------------------------------------------- |
| S0–S1   | Synthetic trajectories and sensor noise generated in `adlab`   | ours (Apache-2.0)                              | laptop CPU                              | Ground truth is known, so filter consistency (NEES) can be measured                               |
| S2, S6  | [HighwayEnv](https://github.com/Farama-Foundation/HighwayEnv)  | MIT                                            | laptop CPU                              | Planning and scenario runs, 100+ seeds                                                            |
| S3, S6  | [MetaDrive](https://github.com/metadriverse/metadrive)         | Apache-2.0                                     | laptop CPU (macOS supported per README) | Control and closed-loop runs                                                                      |
| S4      | [Zenseact Open Dataset (ZOD)](https://github.com/zenseact/zod) | dataset CC BY-SA 4.0 · devkit MIT              | Colab GPU for inference                 | Commercial use permitted; share-alike applies to derived _data_ you publish                       |
| S5, S7  | Logs produced by our own S2/S3/S6 runs                         | ours                                           | laptop CPU                              | Lets S7 agents be evaluated on data we may publish                                                |
| A1 / M1 | Locally generated highway-v0 and merge-v1 episode logs         | HighwayEnv simulator: MIT; no external dataset | laptop CPU                              | Raw logs remain under outputs/; schema and aggregate evidence are in aspice/09-data-management.md |

## Allowed only with a recorded sign-off (non-commercial)

| Dataset                             | Licence / terms                | Why it matters                                                                               | Caution                                                                                                                                                  |
| ----------------------------------- | ------------------------------ | -------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| nuScenes (incl. v1.0-mini)          | CC BY-NC-SA 4.0 + Terms of Use | The standard small benchmark for detection (mAP/NDS), tracking (AMOTA) and prediction splits | Non-commercial; publish code and metrics only                                                                                                            |
| KITTI                               | CC BY-NC-SA 3.0                | Classic odometry/detection data                                                              | Non-commercial                                                                                                                                           |
| Waymo Open Dataset / Motion         | Waymo non-commercial terms     | Large motion-forecasting benchmark                                                           | Redistribution only to registered users                                                                                                                  |
| Argoverse 2 (incl. Scenario Mining) | CC BY-NC-SA 4.0 + terms        | RefAV scenario-mining benchmark                                                              | The Argoverse FAQ gives "an engineer at an autonomous vehicle company" training a prototype as a **prohibited** use — treat as off-limits unless cleared |

## Code licences to know before you copy

| Safe to fork or vendor (permissive)                                                                                                                                                                                                                                                                 | Read only (restrictive or no licence)                                                                                                                       |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PythonRobotics (MIT) · FilterPy (MIT) · HighwayEnv (MIT) · MetaDrive (Apache-2.0) · nuscenes-devkit (Apache-2.0) · OpenPCDet (Apache-2.0) · trajdata (Apache-2.0) · NAVSIM (Apache-2.0) · CARLA ScenarioRunner (MIT) · UniAD (Apache-2.0) · DriveLM code (Apache-2.0) · RefAV (MIT) · av2-api (MIT) | Bench2Drive (CC BY-NC-ND 4.0 — no modified versions) · AB3DMOT (academic non-commercial only) · repos with no licence file (all rights reserved by default) |

Licence fields were read from each repository on 2026-12-03. Re-check before
vendoring: licences change.

## Sign-off register

| Date | Dataset | Purpose (stage) | What will be published | Signed off by |
| ---- | ------- | --------------- | ---------------------- | ------------- |
|      |         |                 |                        |               |

## Repository practice

- `data/` and `outputs/` are in `.gitignore`. Keep download scripts, not data.
- Publish code, metrics and small attributed figures only.
- A model trained on NC data is itself marked non-commercial in its README.
