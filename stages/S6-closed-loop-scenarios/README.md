# S6 — Closed-loop, scenario-based verification

**Skill unlocked:** `scenario-based testing` · `system verification & assurance`
**Effort:** 4–5 weeks · **Compute:** laptop CPU · **Data:** HighwayEnv / MetaDrive scenarios (licence-clean)

## Why this stage

Safety arguments for automated driving rest on scenarios: which situations
matter, how they are parametrised, and how the whole stack behaves in closed
loop. Your S2 planner and S3 controller now face cut-ins, merges and hard
brakes. The logs you produce here are the dataset for S7.

## You will be able to

- Go from scenario space to concrete, parametrised scenarios (ISO 34502 style).
- Run closed-loop campaigns and report route completion, collisions, TTC and comfort.
- Write a small assurance-case skeleton and move traceability to a real tool.

## Tasks

1. `aspice/safety/scenarios.md`: ≥ 20 `SCN-` scenarios (cut-in, merge, hard brake, slow lead, lane drop) with parameter ranges.
2. Scenario runner on HighwayEnv or MetaDrive; one test per `SCN-` in `tests/qualification/`.
3. Campaign report: route completion %, collisions per 100 km, min TTC, comfort, by scenario family.
4. `aspice/safety/assurance-case.md` with 2–3 safety performance indicators.
5. Tool confidence: migrate the requirements to sphinx-needs or StrictDoc and show the trace matrix matches `trace_check`.
6. Tag `baseline-s6` and write release notes.

## Gate

| Check | Pass if |
|---|---|
| Scenario coverage | every `SCN-` has a passing or *explained* failing test |
| Campaign | metrics per scenario family; failures filed as Problem issues with causes |
| Tool migration | both tools give the same item and link counts |
| Self-assessment | SWE.6, SYS.4, SYS.5 ≥ 3 |

## ASPICE and safety evidence

SWE.6, SYS.4, SYS.5 · ISO 34502 scenarios · UL 4600 / ISO/PAS 8800 assurance skeleton.

## References

- [CARLA ScenarioRunner](https://github.com/carla-simulator/scenario_runner) (MIT; needs a GPU — read for scenario design).
- [NAVSIM](https://github.com/autonomousvision/navsim) (Apache-2.0) — Dauner et al., NeurIPS 2024 Datasets & Benchmarks, arXiv:2406.15349 (PDM score).
- Bench2Drive (CC BY-NC-ND 4.0) — read the metric definitions only.

## Retrospective (fill at close)
