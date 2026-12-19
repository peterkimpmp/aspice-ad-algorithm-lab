# A3 development disagreement review

Review date: 2026-12-11 (Asia/Seoul). AI-assisted post-prediction review;
not a blind repeat or independent human adjudication. Recommendations remain
subject to human review. No reference labels, evidence intervals or predictions
were changed, and no model was rerun.

| Episode | Inspected window (s) | Recommendation | Finding |
| --- | --- | --- | --- |
| 000006 | 27–32 | Retain ego_lane_change_conflict | Model closing diagnosis is not supported by the identified interaction with a faster vehicle behind in the destination lane. |
| 000028 | 1–6 | Retain ego_lane_change_conflict; correct rationale | Ego moves lane 1→2, not 3→2. Closing remains an alternative contributing factor. |
| 000174 | 30–35 | Retain uncertain | Both entry into a slower vehicle's lane and closing are supported; primary factor remains unresolved. |
| 000162 | 28–33 | Retain uncertain | Both entry into a slower vehicle's lane and closing are supported; primary factor remains unresolved. |

## Recorded evidence

### episode-000006

At 31 s, vehicle-0000 is 3.412 m behind ego in lane 2 and travels at 21.277 m/s versus ego 20.000 m/s. Ego moves from lane 1 (y=3.999 m) to lane 2 (y=6.950 m) over 31–32 s; both vehicles are first recorded crashed at 32 s. This supports ego lateral conflict rather than ego closing on a slower leader.

### episode-000028

Vehicle-0001 moves from lane 3 toward lane 2 during 3–5 s. Ego remains in lane 1 at 5 s, then moves right into lane 2 during 5–6 s. Target relative x decreases from 15.891 to 5.036 m; both are recorded crashed at 6 s. Closing is supported as an alternative, but the final lateral manoeuvre supports retaining the primary reference factor.

### episode-000174

During 33–34 s ego moves from lane 2 into lane 1, where vehicle-0002 is slower. Relative x decreases from 9.654 to 6.251 m. At 34 s ego speed is 24.999 m/s versus 21.402 m/s; the following FASTER transition ends with both crashed at 35 s. Lateral entry and longitudinal closing are both supported; the guide gives no priority that resolves this combination.

### episode-000162

During 31–32 s ego moves from lane 2 into lane 1, where vehicle-0005 is slower. Relative x decreases from 10.954 to 6.013 m. At 32 s ego speed is 24.996 m/s versus 19.810 m/s; the following FASTER transition ends with both crashed at 33 s. Lateral entry and longitudinal closing are both supported; retain uncertainty about the primary factor.

## Rationale erratum for episode-000028

The first-pass text says ego moved from lane 3 to lane 2. The observations show
that **the other vehicle moved from lane 3 to lane 2**, while **ego moved from
lane 1 to lane 2**. The proposed replacement text is retained in
[disagreement-review.json](disagreement-review.json), alongside the original.
The frozen first-pass file is unchanged.

## Interpretation and next evaluation gate

All four retain collision as the focal failure. Both LLM modes predicted
longitudinal_closing for all four; two cases favor the existing lane-change
interpretation, while two remain ambiguous about the primary factor. This is
not evidence that every reference is correct. Centre-to-centre longitudinal
distances are not bumper gaps; sampled states cannot identify exact contact
instants or conclusively establish collision partners.

Existing development results stay unchanged: cause matches rules 7/10,
tools 6/10, summary-only 6/10; evidence hits 0/10, 2/10, 0/10. The original
reference windows remain the scoring targets. Inspecting a longer window here
does not silently replace them or resolve the broader evidence-window problem.

Before running the evaluation subset:

1. Freeze the chosen prompts, thresholds, window-menu protocol, model digest,
   metric definitions and reference version in a reproducible snapshot.
2. Enable and test explicit evaluation-subset selection in the local batch
   runner, which currently permits development only; retain leakage checks.
3. Run each method once on the 10 predefined evaluation IDs, retaining failures
   and complete accounting. Do not tune methods on those results.
4. Report previously exposed, provisional references and unresolved A2 review
   limitations; do not describe this as independent unseen gold evaluation.

This review does not close issue #10 or #11. Source observation hashes match
the recorded development metadata. Structured evidence, input hashes and
unaltered evaluated predictions are in the accompanying JSON.
