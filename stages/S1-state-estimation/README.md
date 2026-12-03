# S1 — State estimation: KF, EKF, UKF, particle filter

**Skill unlocked:** `state-estimation` · `requirements-first development`
**Effort:** 3–4 weeks · **Compute:** laptop CPU · **Data:** synthetic GNSS + IMU from the S0 model

## Why this stage

Localisation and tracking are filters. Building them on synthetic data with
known ground truth lets you measure not only error but *consistency* — whether
the filter's own uncertainty is honest. This is also where the first real
requirement chain and the HARA-lite start.

## You will be able to

- Derive and implement KF, EKF, UKF and a particle filter.
- Fuse GNSS and IMU, and test filter consistency with NEES/NIS.
- Write testable requirements and trace them to tests.

## Tasks

1. Fill `aspice/01-stakeholder-needs.md` and `aspice/safety/hara.md` for Highway Assist-lite (STK-, SG-).
2. Derive 3–5 `SYS-` items and the `SWR-` items for the estimator in `stages/S1-state-estimation/requirements.md`.
3. Implement EKF (GNSS + IMU) with tests tagged `@pytest.mark.req`.
4. Add UKF and a particle filter behind the same interface.
5. Notebook or report: RMSE, NEES consistency and runtime for all three.
6. Turn on strict traceability: repository variable `TRACE_STRICT=1`.

## Gate

| Check | Pass if |
|---|---|
| Position RMSE (EKF, nominal noise) | below the target you set in your `SWR-` item, with the reason for the target |
| Consistency | ≥ 90 % of NEES values inside the 95 % χ² band |
| Traceability | `trace_check --strict` green; every `SWR-` has a test |
| Self-assessment | SYS.1, SYS.2, SWE.1 ≥ 3 |

## ASPICE and safety evidence

SYS.1, SYS.2, SWE.1 · SWE.4 · ISO 26262-3 HARA-lite (safety goals `SG-`).

## References

- [FilterPy](https://github.com/rlabbe/filterpy) (MIT) and R. Labbe, *Kalman and Bayesian Filters in Python* (check the book's licence before reuse).
- Julier & Uhlmann, "Unscented filtering and nonlinear estimation," Proc. IEEE 92(3), 2004, doi:10.1109/JPROC.2003.823141.

## Stretch

Add a GNSS outage and show how long the IMU-only prediction stays within 1 m.

## Retrospective (fill at close)
