# aspice/ — work products of the lab feature

The whole lab builds one feature step by step, so every stage adds to the same
chain of evidence:

> **Highway Assist-lite** — lane keeping, adaptive cruise and lane change on a
> simulated highway (HighwayEnv / MetaDrive), with a perception module (S4), a
> motion predictor (S5) and an off-board LLM agent that mines scenarios and
> triages failures from the logs (S7).

| File | Process (PAM 4.1) | IDs | Filled in |
|---|---|---|---|
| `00-project-plan.md` | MAN.3 | — | S0 |
| `01-stakeholder-needs.md` | SYS.1 | `STK-` | S1 |
| `02-system-requirements.md` | SYS.2 | `SYS-` | S1 |
| `03-system-architecture.md` | SYS.3 | — | S2 |
| `04-software-architecture.md` + `adr/` | SWE.2 | — | S2 |
| `stages/*/requirements.md` | SWE.1 | `SWR-` | S1 onward |
| `05-verification-strategy.md` | SWE.4–6, SYS.4–5 | — | S1, revised S6 |
| `06-ml-requirements.md` | MLE.1 | `MLR-`, `DAT-` | S4 |
| `07-ml-architecture-and-training.md` | MLE.2, MLE.3 | — | S4–S5 |
| `08-ml-test-approach.md` | MLE.4 | — | S4 |
| `09-data-management.md` | SUP.11 | — | S4 |
| `safety/hara.md` | ISO 26262-3 (lite) | `SG-` | S1 |
| `safety/triggering-conditions.md` | ISO 21448 | `TC-` | S4 |
| `safety/scenarios.md` | ISO 34502 | `SCN-` | S6 |
| `safety/assurance-case.md` | ISO/PAS 8800 · UL 4600 (lite) | — | S6 |
| `10-self-assessment.md` | all | — | every stage close |

## Writing an item

````markdown
### SYS-004 — Keep a time gap to the lead vehicle
Derived from: STK-002, SG-001
The system shall keep a time gap of at least 1.5 s to the lead vehicle at
speeds between 60 and 120 km/h.
Verification: simulation scenario SCN-003 (S6)
````

- One `###` heading per item; `Derived from:` on the next line.
- "Shall" sentences, one testable condition each, with units.
- Run `python tools/trace_check.py --write aspice/trace-matrix.md` before a PR.
