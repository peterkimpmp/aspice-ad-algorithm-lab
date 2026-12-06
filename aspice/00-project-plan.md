# Project plan (MAN.3)

<!-- Fill in during S0. Keep it to one screen; update it when the plan changes
     and say why in the PR (that re-plan record is CL2 evidence). -->

## Objective

<!-- One sentence: what you will be able to show at the end of S7. -->

By the end of S7, demonstrate a reproducible simulation-based autonomous-driving pipeline and LLM-assisted scenario-mining/failure-triage tools, evaluated against baselines with requirement-to-test traceability and reviewed PRs.

## Scope

| In                                                                                                                    | Out                                                                                                                     |
| --------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| S0–S7 algorithms, simulation, measured evaluations, ASPICE work products, scoped epic missions, and OSS contributions | Real-vehicle deployment, production safety certification, large-scale model training, and raw data/model weights in Git |

## Stages and dates

| Stage | Planned start | Planned end | Actual end | Note                                              |
| ----- | ------------- | ----------- | ---------- | ------------------------------------------------- |
| S0    | 2026-12-07    | 2026-12-27  |            | 3 weeks; setup checks passed before planned start |
| S1    | 2026-12-28    | 2027-01-24  |            | 4 weeks                                           |
| S2    | 2027-01-25    | 2027-02-21  |            | 4 weeks                                           |
| S3    | 2027-02-22    | 2027-03-14  |            | 3 weeks                                           |
| S4    | 2027-03-15    | 2027-04-25  |            | 6 weeks                                           |
| S5    | 2027-04-26    | 2027-06-06  |            | 6 weeks                                           |
| S6    | 2027-06-07    | 2027-07-11  |            | 5 weeks                                           |
| S7    | 2027-07-12    | 2027-09-05  |            | 8 weeks                                           |

Dates are provisional; progression depends on stage gates and mentor review.
Epic missions share the 10 h/week budget. Confirm their scope and target dates
with the mentor; record any resulting schedule changes below.

## Weekly rhythm

<!-- Hours per week, review day, report day (Sunday). -->

10 h/week: learning/design 2 h, implementation 5 h, tests/PRs/revisions 2 h,
and reporting/planning 1 h. Target Friday for PR submission and review requests;
address feedback when received. Every Sunday, add progress/YYYY-MM-DD.md
(done, rhythm kept, blocked, next week). Record AI assistance and manual checks in PRs.

## Risks

| Risk                                                                | Likelihood | Impact                                    | Response                                                                                            |
| ------------------------------------------------------------------- | ---------- | ----------------------------------------- | --------------------------------------------------------------------------------------------------- |
| Job preparation and parallel epic missions exceed the weekly budget | High       | Schedule delays                           | Prioritise with the mentor, split work into small issues, and log re-plans                          |
| Gaps in vehicle dynamics, estimation, or coordinate-frame knowledge | Medium     | Incorrect implementations or failed gates | Use small analytic examples, unit tests, and baseline comparisons; ask questions in issues          |
| Laptop compute or dataset licence constraints                       | Medium     | Later experiments become impractical      | Start with synthetic/small permitted datasets and CPU baselines; agree on reduced scope when needed |

## Re-plan log

| Date | Change | Reason |
| ---- | ------ | ------ |
