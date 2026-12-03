# Reading list and where to follow the field

Stage-specific papers and repositories are listed in each stage README. This
page holds the cross-cutting ones.

## Surveys to read first

- Paden et al., "A survey of motion planning and control techniques for self-driving urban vehicles," IEEE T-IV 2016 (arXiv:1604.07446) — S2–S3 backbone.
- Chen et al., "End-to-end autonomous driving: challenges and frontiers," IEEE TPAMI 2024 (arXiv:2306.16927) — S5.
- Yang et al., "LLM4Drive: a survey of large language models for autonomous driving," arXiv:2311.01043 — S7 (with the companion list [Awesome-LLM4AD](https://github.com/Thinklab-SJTU/Awesome-LLM4AD)).

## Behind the epics

- Menzel, Bagschik and Maurer, "Scenarios for development, test and validation of automated vehicles," IEEE IV 2018 (arXiv:1801.08598) — the functional, logical and concrete scenario terms used in Epic B and S6.
- Epic A and Epic C build on the S7 references (RefAV, DriveLM, the VLM reliability study).

## Standards (read the official overview pages; do not commit the texts)

Automotive SPICE PAM 4.1 (VDA QMC, 2026) · ISO 26262:2018 · ISO 21448:2022 ·
ISO 34502:2022 · ISO/PAS 8800:2024 · UL 4600 Ed. 3 · ISO/SAE 21434:2021 ·
ISO/IEC/IEEE 29148:2018 (requirement quality, Epic C).
See [aspice-lite.md](aspice-lite.md) for where each one enters the lab.

## Venues

| Venue | Why follow it |
|---|---|
| IEEE Transactions on Intelligent Vehicles (T-IV) | Vehicle-centric autonomy, planning and control surveys |
| IEEE Transactions on Intelligent Transportation Systems (T-ITS) | System-level and traffic-facing work |
| IEEE Robotics and Automation Letters (RA-L) | Fast robotics papers, often presented at ICRA/IROS |
| IEEE TPAMI | Long-form vision and ML papers and surveys |
| CVPR / ICCV / ECCV (+ the WAD workshops and challenges) | Perception, end-to-end and VLM driving work |
| ICRA / IROS | Estimation, planning, control, systems |
| CoRL | Robot learning, learned planners |
| IEEE ITSC / IEEE IV | Applied driving evaluation, scenario-based testing |
| NeurIPS Datasets & Benchmarks | New driving datasets and benchmarks (e.g. NAVSIM) |

## Habit

One paper a week, logged in your weekly report: the question it answers, the
metric it uses, and one thing you would test differently.
