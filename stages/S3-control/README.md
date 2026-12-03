# S3 — Control: pure pursuit, Stanley, LQR, MPC

**Skill unlocked:** `vehicle-control` · `integration verification`
**Effort:** ~3 weeks · **Compute:** laptop CPU · **Data:** MetaDrive (Apache-2.0) or the S0 model

## Why this stage

The controller closes the loop between the plan and the vehicle. Comparing
four controllers under the same speeds and limits teaches the trade-off between
simplicity, tracking accuracy and actuator effort — and the first integration
test (planner + controller) lives here.

## You will be able to

- Implement pure pursuit, Stanley, LQR and a linear MPC with actuator limits.
- Compare controllers with fair, repeatable metrics.
- Write integration verification for planner + controller.

## Tasks

1. `SWR-` items for tracking accuracy and actuator limits.
2. Implement the four controllers behind one interface.
3. Benchmark at three speeds on the same reference path.
4. `tests/integration/`: S2 planner + S3 controller in closed loop (SWE.5).
5. Log every limit violation as a *Problem* issue and close it with a cause (SUP.9).

## Gate

| Check | Pass if |
|---|---|
| RMS cross-track error | below your `SWR-` target at all three speeds for the chosen controller |
| Steering-rate limit | zero violations in the integration run |
| Integration tests | green in CI, tagged with `SWR-` IDs |
| Self-assessment | SWE.3, SWE.4, SWE.5 ≥ 3 |

## ASPICE evidence

SWE.3, SWE.4, SWE.5 · SUP.9.

## References

- [MetaDrive](https://github.com/metadriverse/metadrive) (Apache-2.0) · PythonRobotics `PathTracking` (MIT).
- Paden et al. 2016 (control section), as in S2.

## Retrospective (fill at close)
