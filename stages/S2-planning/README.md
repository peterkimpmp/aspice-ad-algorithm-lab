# S2 — Planning: search, Frenet lattice, behaviour

**Skill unlocked:** `motion-planning` · `architecture & ADRs`
**Effort:** ~4 weeks · **Compute:** laptop CPU · **Data:** HighwayEnv (MIT)

## Why this stage

A planner turns a goal and a world model into a trajectory that is safe,
comfortable and feasible. Cost design is where engineering judgement shows,
and the S6 scenarios will stress exactly this module.

## You will be able to

- Implement A* / Hybrid A* and a Frenet-frame lattice planner.
- Design and justify a cost function (safety, progress, comfort).
- Write a system and software architecture with ADRs.

## Tasks

1. `aspice/03-system-architecture.md` and `aspice/04-software-architecture.md` (static + dynamic views).
2. One ADR for the planner choice (e.g. Frenet lattice vs sampling vs optimisation).
3. Frenet lattice planner with a behaviour layer (IDM for speed, MOBIL-style lane change).
4. Run it as an agent in HighwayEnv over 100 seeds; log every run.

## Gate

| Check | Pass if |
|---|---|
| Collision rate (100 seeds, default traffic) | ≤ the target in your `SWR-`, stated with a baseline (HighwayEnv IDM agent) |
| Comfort | max jerk and planning time per cycle reported |
| Architecture | blocks trace to `SYS-`; ≥ 1 ADR accepted in review |
| Self-assessment | SYS.3, SWE.2 ≥ 3 |

## ASPICE evidence

SYS.3, SWE.2 (+ ADRs) · SWE.4.

## References

- [HighwayEnv](https://github.com/Farama-Foundation/HighwayEnv) (MIT) · PythonRobotics planning modules (MIT).
- Paden et al., "A survey of motion planning and control techniques for self-driving urban vehicles," IEEE T-IV 1(1), 2016, doi:10.1109/TIV.2016.2578706 (arXiv:1604.07446).
- Werling et al., "Optimal trajectory generation for dynamic street scenarios in a Frenét frame," ICRA 2010, doi:10.1109/ROBOT.2010.5509799.
- Dolgov et al., "Path planning for autonomous vehicles in unknown semi-structured environments," IJRR 2010, doi:10.1177/0278364909359210.

## Retrospective (fill at close)
