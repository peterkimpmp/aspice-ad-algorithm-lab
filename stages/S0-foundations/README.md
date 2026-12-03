# S0 — Foundations: vehicle model, frames and the lab loop

**Skill unlocked:** `vehicle-kinematics` · `reviewed-PR workflow`
**Effort:** 2–3 weeks at ~10 h/week · **Compute:** laptop CPU · **Data:** synthetic only

## Why this stage

Every later algorithm — filters, planners, controllers — moves a vehicle model
through coordinate frames. Getting frames and units wrong is the most common
silent bug in driving code. S0 also installs the working loop (issue → branch
→ test → PR → review) that the rest of the lab relies on.

## You will be able to

- Explain and implement the kinematic bicycle model and Ackermann steering.
- Convert poses between map, ego and sensor frames (SE(2), SE(3)).
- Run the full lab loop: issue, branch, requirement, test, PR, review, merge.

## Tasks (one issue each)

1. Set up: `pip install -e ".[dev,s0]"`, run `pytest`, fill `aspice/00-project-plan.md` (MAN.3).
2. `adlab/frames.py`: SE(2)/SE(3) transforms with inverse and compose.
3. `adlab/kinematics.py`: kinematic bicycle model, fixed-step integrator.
4. Plot a constant-steer run and compare with the analytic turn radius.
5. OSS warm-up: read `sillok-os/sillok` CONTRIBUTING, run one example, and
   open one issue or a docs PR from your fork (see README → OSS track).

## Gate (all must hold)

| Check | Pass if |
|---|---|
| Frame round trip (map → ego → map) | max error < 1e-9 on 1,000 random poses |
| Bicycle model, constant steer δ | simulated radius within 1 % of R = L / tan δ |
| CI | green on `main`; ≥ 3 merged PRs with the template filled |
| Self-assessment | SUP.8 and SWE.4 ≥ 3 in `aspice/10-self-assessment.md` |

## ASPICE evidence

SUP.8 (Git + PR-only `main`, first tag `baseline-s0`) · SUP.9/10 (issue forms in
use) · MAN.3 (plan) · SWE.3/SWE.4 (units + unit tests).

## References

- [PythonRobotics](https://github.com/AtsushiSakai/PythonRobotics) (MIT) — read, do not copy blindly; it is teaching code.
- Kong et al., "Kinematic and dynamic vehicle models for autonomous driving control design," IEEE IV 2015, doi:10.1109/IVS.2015.7225830.
- Sakai et al., "PythonRobotics: a Python code collection of robotics algorithms," arXiv:1808.10703.

## Stretch

Add a dynamic (linear tyre) bicycle model and plot where it departs from the
kinematic one at 10, 20 and 30 m/s.

## Retrospective (fill at close)

- Gate results:
- What failed first:
- What I would do differently:
