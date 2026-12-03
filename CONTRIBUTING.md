# How work flows in this lab

The lab is run like a small automotive software project: every change starts
from a stage issue, carries requirement IDs, and lands through a reviewed pull
request. That loop *is* the ASPICE practice (SUP.8 configuration management,
SUP.9/SUP.10 problem and change handling, SWE.4 unit verification) — the
process is learned by doing it, not by reading about it.

## The loop

1. **Pick an issue from the [board](https://github.com/users/peterkimpmp/projects/3)**, either a stage task or an epic feature, or open one with the *Stage task* or *Feature* form. Stage tasks aim for ≤ 4 hours; features are `size:S` (≤ 4 h) or `size:M` (≤ 8 h). See [docs/backlog.md](docs/backlog.md).
2. **Branch** from `main`: `s<stage>/<short-topic>` (e.g. `s1/ekf-gnss-imu`), or `<feature>/<short-topic>` for epic work (e.g. `a1/episode-logger`).
3. **Write the requirement first** (Stage 1 onward) in the stage's
   `requirements.md`, then the test that verifies it, then the code.
4. **Commit small** with a clear message: `s1: add EKF predict step (SWR-012)`.
5. **Open a PR** — the template asks for requirement IDs, evidence and what is
   still wrong. CI runs ruff, pytest and `tools/trace_check.py`.
6. **Review** — the mentor reviews within 48 h. Address comments with new
   commits; the PR is squash-merged.
7. **Close the stage** with a short retrospective in the stage README
   (metric achieved, what failed, what you would do differently).

## Make your contributions count on your profile

GitHub only credits commits whose author email is linked to your account.
Check once:

```sh
git config user.email        # must be an address listed at github.com/settings/emails
```

## Weekly report (every Sunday)

Add `progress/YYYY-MM-DD.md` with four lines — done · rhythm kept · blocked ·
next week. Post only the link in the chat. Questions about a task go in that
issue as a comment, so the answer stays with the work.

## Ground rules

- No raw datasets, model weights or videos in Git; record the source and
  licence in `docs/datasets-and-licenses.md` instead.
- Cite papers and repositories you borrow ideas from in the stage README.
- AI assistants are welcome; say in the PR what you checked by hand.
