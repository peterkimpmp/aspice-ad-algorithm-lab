# ASPICE-lite — the process half of the lab

> **Point** — every stage produces working code *and* the evidence an
> Automotive SPICE assessor would look for. The lab follows **Automotive SPICE
> PAM 4.1** (VDA QMC, August 2026). 4.0 (November 2023) is now a legacy version
> and differs only slightly: 4.1 removed MLE.2.BP5 and made editorial fixes.

This page paraphrases process purposes and base-practice IDs only. The PAM may
not be redistributed, so never commit the PDF or copy its text. Download it
yourself from vda-qmc.de. A Korean translation of 4.0 is available there.

## 1. Processes the lab exercises

| ID | In one line | Where it shows up in this repo | First stage |
|---|---|---|---|
| MAN.3 | Plan and steer the project | Milestones per stage, `aspice/00-project-plan.md`, weekly `progress/` | S0 |
| SUP.8 | Keep configuration items intact | Git, PR-only changes to `main`, tags `baseline-sN` | S0 |
| SUP.9 / SUP.10 | Record, analyse and close problems and change requests | *Problem* and *Change request* issue forms | S0 |
| SYS.1 | Gather and track stakeholder needs | `aspice/01-stakeholder-needs.md` (`STK-`) | S1 |
| SYS.2 | Specify and analyse system requirements | `aspice/02-system-requirements.md` (`SYS-`) | S1 |
| SYS.3 | Static and dynamic system architecture | `aspice/03-system-architecture.md` | S2 |
| SWE.1 | Software requirements traced to system requirements | `stages/*/requirements.md` (`SWR-`) | S1 |
| SWE.2 | Software architecture and interfaces | `aspice/04-software-architecture.md` + `aspice/adr/` | S2 |
| SWE.3 | Detailed design and units | `src/adlab/*` with docstrings naming the `SWR` | S0 |
| SWE.4 | Unit verification | `tests/` with `@pytest.mark.req` | S0 |
| SWE.5 | Component and integration verification | `tests/integration/` (planner + controller, tracker + detector) | S3 |
| SWE.6 | Software verification against software requirements | `tests/qualification/` + metric reports | S6 |
| SYS.4 / SYS.5 | Integration verification / system verification | Closed-loop scenario runs in simulation | S6 |
| VAL.1 | Fit for intended use | Short validation note against the `STK` needs | S7 |
| SUP.11 | ML data management, quality and bias | `aspice/09-data-management.md` + datasheet | S4 |
| MLE.1 | ML requirements and **ML data requirements** (ODD, distributions) | `MLR-` / `DAT-` items | S4 |
| MLE.2 | ML architecture, pre/post-processing, hyper-parameter ranges | `aspice/07-ml-architecture-and-training.md` | S4 |
| MLE.3 | Train against an approach with entry/exit criteria | Model card + training log | S5 |
| MLE.4 | Test the trained and deployed model; the test set is never used for training | `aspice/08-ml-test-approach.md` | S4 |
| SUP.1 | Independent quality assurance | Mentor PR review = review evidence; self-audit at S7 | S7 |

## 2. What changed from 3.1 to 4.x (worth knowing in an interview)

- **Traceability and consistency are one base practice.** It reads "ensure
  consistency and establish bidirectional traceability". The PAM warns that
  links alone do not prove consistency. In this repo, `tools/trace_check.py`
  proves the links and the PR checklist covers consistency.
- **"Test" became "verification".** SWE.5 is now component and integration
  verification, SWE.6 is software verification, SYS.5 is system verification.
  A *verification measure* can be a test, measurement, simulation, review or
  analysis.
- **"Information items" replaced work products.** The PAM does not prescribe
  any file structure, so the layout here is one valid choice, not the
  required one.
- **New processes:** MLE.1–4, SUP.11, VAL.1 and HWE.1–4. Removed: SUP.2,
  SUP.4, SUP.7 and the ACQ group.

## 3. Capability level 1 vs 2 — what a repo can show

| Level | Rating rule (PAM 4.1) | Evidence in this lab |
|---|---|---|
| CL1 | PA 1.1 rated L or F | The base practices happened: requirements, architecture, code, tests and consistent links exist |
| CL2 | PA 1.1 F, and PA 2.1 + PA 2.2 at least L | PA 2.1: plan, objectives, monitoring and adjustment (milestones, weekly reports, re-plans). PA 2.2: templates with acceptance criteria, reviewed and baselined work products (PRs, tags) |

Rating bands: N ≤ 15 % · P > 15–50 % · L > 50–85 % · F > 85 %.

## 4. Self-assessment rubric (scored at each stage close)

| Score | Band | What it looks like |
|---|---|---|
| 0 | N | Nothing for this process yet |
| 1 | P | Files exist but are untraced or contradict each other |
| 2 | L | Most base practices evidenced; trace check still has gaps |
| 3 | F (CL1-like) | Every base practice maps to a file; CI and `trace_check --strict` green; consistency reviewed |
| 4 | CL2-like | Plus planned and monitored (milestone, re-plan noted), template-driven, reviewed and tagged |

A self-rating is a learning tool, not an assessment. Only certified assessors
produce real ratings, and SUP.1 needs independence — the mentor's review
stands in for it here.

## 5. Safety standards — where a junior touches each

| Standard | Touchpoint in the lab | Stage |
|---|---|---|
| ISO 26262:2018 (Part 3) | HARA-lite for the lab feature: hazards → S/E/C → ASIL → safety goals (`SG-`) | S1 |
| ISO 21448:2022 (SOTIF) | Catalogue of triggering conditions (`TC-`) — rain, glare, faded markings, occlusion — feeding perception and scenario tests | S4 |
| ISO 34502:2022 | Scenario space → critical scenarios → concrete parametrised scenarios (`SCN-`) | S6 |
| ISO/PAS 8800:2024 | AI safety requirements, dataset lifecycle and AI V&V — maps onto SUP.11 and MLE.1–4 | S4–S7 |
| UL 4600 (Ed. 3) | Goal-based safety-case skeleton with safety performance indicators | S6 |
| ISO/SAE 21434:2021 | Awareness only (cybersecurity, TARA) | — |

Clause numbers are quoted only where the official table of contents was
checked. Do not invent clause references in your own documents.

## 6. Tooling path

| Stage | Tool | Why |
|---|---|---|
| S0–S5 | Markdown + `tools/trace_check.py` | Zero setup; you see exactly what traceability means |
| S6 | Migrate to [sphinx-needs](https://github.com/useblocks/sphinx-needs) (MIT, 9.3.0) or [StrictDoc](https://github.com/strictdoc-project/strictdoc) (Apache-2.0, 0.33.0) and compare the two outputs | Tool confidence: show that the new tool reproduces the old matrix — the same idea as ISO 26262-8 tool qualification |

Open examples to study: Eclipse S-CORE
[`process_description`](https://github.com/eclipse-score/process_description)
(ASPICE base practices stored as linkable items, folder templates) and
openpilot's [`docs/SAFETY.md`](https://github.com/commaai/openpilot/blob/master/docs/SAFETY.md)
(a short, honest public safety statement).
