# How the backlog works

> **Point** — issues are the units of work, pull requests are the results,
> the project board is the plan, and the weekly `progress/` note is the
> report. Chat carries only "please look at this" links.

Board: [ADLab backlog](https://github.com/users/peterkimpmp/projects/3) ·
Issues: [open](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues)

## Two tracks on one board

| Track | What it builds | Milestones | Labels |
|---|---|---|---|
| Stage track (long-term) | The skills S0–S7, each granted at a gate ([skill-tree.md](skill-tree.md)) | `S0 Foundations` … `S7 LLM agent capstone` | `stage-task` |
| Epic track (short missions) | Three product goals that use those skills end to end | `M1`, `M2`, `M3` — two to four weeks each | `epic`, `feature`, `epic:*` |

`mission:short` marks what is due within about three weeks, whichever track it
belongs to. `mission:long` marks work that is planned but not yet pulled in.

## The three epics form one small data flywheel

```mermaid
flowchart LR
  B[Epic B<br/>scenario campaigns] -- run logs --> A[Epic A<br/>failure triage]
  A -- failure + evidence --> C[Epic C<br/>spec-grounded agent]
  C -- change request --> B
```

| Epic | The question it answers | MVP mission | Grows in |
|---|---|---|---|
| [A · Failure-triage agent](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/6) | Why did this run fail, and can an agent say so as well as a person? | M1 · Wed 9 Dec 2026 | S7 |
| [B · Virtual validation](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/7) | Does a change make any scenario family worse? | M2 · Sun 10 Jan 2027 | S2, S3, S6 |
| [C · Spec-grounded agent](https://github.com/peterkimpmp/aspice-ad-algorithm-lab/issues/8) | Which requirement covers this, and can every sentence be checked? | M3 · Sun 31 Jan 2027 | S7 |

Each epic issue holds its hypothesis, leading indicators, MVP scope and
non-functional requirements; its features are linked as sub-issues.

## Labels

| Family | Labels | Tells you |
|---|---|---|
| Type | `epic` · `feature` · `stage-task` · `problem` · `change-request` | What kind of issue it is |
| Epic | `epic:failure-triage` · `epic:virtual-validation` · `epic:spec-agent` | Which epic a feature belongs to |
| Horizon | `mission:short` · `mission:long` | Now, or later |
| Domain | `domain:av-stack` · `domain:safety-sotif` · `domain:aspice-requirements` | Which automotive knowledge the task trains |
| Tech | `tech:llm-agent` · `tech:evaluation` · `tech:simulation` · `tech:data-pipeline` | Which engineering skill the task trains |
| Size | `size:S` (≤ 4 h) · `size:M` (≤ 8 h) | Anything bigger is split before it starts |

## The rhythm of a mission

1. **Plan (first day).** Pull issues from `mission:long` into the mission:
   set the milestone, relabel `mission:short`, and write the mission goal as
   one line in a comment on the epic.
2. **Build.** One branch and one pull request per feature. Questions go in
   the issue as comments mentioning the mentor, so the answer stays with the
   work.
3. **Review.** The mentor reviews pull requests within 48 hours.
4. **Close (last day).** The demo is the merged pull requests plus one
   results table. Add a three-line retrospective comment on the epic: what the
   numbers say, what failed, what comes next.
5. **Every Sunday.** `progress/YYYY-MM-DD.md` in four lines (done · rhythm
   kept · blocked · next week).

## Ready and done

| | A feature is … when |
|---|---|
| Ready | its goal has a number, its requirement IDs are named, its data source is licence-clean, and it fits `size:M` |
| Done | its pull request is merged with CI green, `trace_check` reports no errors, its numbers regenerate with one command, and the issue is closed with a link to the evidence |

## Using the board

Open the board, then choose **View → Layout → Board** to see the Status
columns (Todo · In Progress · Done). Filter with labels, for example
`label:mission:short` for this mission, or `label:tech:evaluation` to see
every task that trains evaluation. New issues are added with
`gh issue create … --project "ADLab backlog"`.
