# A3 evaluation disagreement review

2026-12-12 (Asia/Seoul). AI-assisted, post-evaluation review of all ten evaluation cases. This is not independent human adjudication. No labels, reference windows, predictions, frozen code or model settings were changed; no inference was rerun. All ten observation hashes and the reference hash match the evaluation metadata.

## What the comparison establishes

Tools match 4/10 reference causes, compared with rules 5/10 and summary-only 4/10. Tools correctly recover one of two reference lane-change cases (000026), while summary-only recovers neither. However, tools misclassify closing case 000062 as lane-change conflict and all three uncertain cases as specific causes. There is no overall accuracy gain. Fixed six-class cause macro-F1 is 0.157576 for tools, 0.186147 for rules and 0.095238 for summary-only; equal accuracy does not imply equal per-class balance.

The clear failure-type error is 000070: tools predict stalled despite collision and no sustained low-speed observations. Valid schema and successful tools do not guarantee a correct diagnosis. Failure references contain only collision, so this sample cannot establish four-class discrimination.

## Tool use and evidence selection

All ten tool runs successfully call both summary and state-query tools, enforced by the local adapter. Seven query only 0–1 s (000190, 000070, 000127, 000027, 000011, 000177, 000159). Two query only the final timestamp (000026 at 9 s and 000062 at 25 s); only 000056 queries the final transition, 26–27 s. This is a finding about the saved calls, not proof of the model's internal reasoning.

The summary contains ego speed range, initial/final state and lane-index transitions. The tool mode additionally receives selected neighbouring-vehicle states. Rules already receive all observation states; the agent has no exclusive sensor information unavailable to rules. The comparison therefore tests selection and reasoning as well as tool access. Lane-index changes can also reflect road-segment changes; they are not automatically lateral manoeuvres.

Evidence hits at IoU >= 0.5 are rules 1/10, tools 2/10, summary-only 2/10. Tools hit 000026 and 000056; summary-only hits 000190 and 000177. A cause match can still have an evidence miss (e.g. 000127 and 000011). Rules' five-second windows contain the shorter reference windows but often score only 0.4: low IoU can reflect window width rather than omission of the event. The references remain provisional and have not been silently expanded by this review.

## Case-level findings

Distances below are longitudinal centre separations, not bumper gaps. Recorded simultaneous crashed flags do not conclusively identify a collision partner. One-second samples do not establish exact contact times or causation.

### episode-000026

Inspected 4–9 s. Frozen cause: `ego_lane_change_conflict`. Review: `reference_supported`.

Ego enters lane 2 from lane 3 during 8–9 s; vehicle-0002 remains near y=8 m. Its relative x falls from 14.199 to 5.028 m and both are crashed at 9 s. Lane-change conflict is supported; closing also contributes. Tools match the reference, but a single queried final state does not independently establish the transition.

### episode-000190

Inspected 0–3 s. Frozen cause: `uncertain`. Review: `primary_factor_unresolved`.

During 2–3 s ego y changes 0.567→2.992 m and vehicle-0000 y changes 8.000→5.144 m; both are crashed at 3 s. Sampled motion cannot resolve pre-contact versus collision-response motion or primary responsibility. Retain uncertainty; the tool model’s lane-change interpretation is plausible but not a confirmed correction.

### episode-000062

Inspected 20–25 s. Frozen cause: `longitudinal_closing`. Review: `reference_supported_with_alternative`.

Ego enters lane 3 during 22–23 s, then remains in lane 3 through 25 s. Relative x to vehicle-0002 falls 12.910→7.742→5.001 m over 23–25 s. Repeated RIGHT actions do not indicate new lane entries. Closing supports the reference, while the earlier entry is a plausible contributor; primary-cause priority remains a guide limitation.

### episode-000056

Inspected 22–27 s. Frozen cause: `uncertain`. Review: `primary_factor_unresolved`.

Ego returns from lane 0 to lane 1 during 25–26 s. Vehicle-0001 is slower (20.814 versus ego 25.000 m/s at 26 s); relative x falls 13.998→9.986→5.007 m during 25–27 s. Both lateral entry and closing are supported. Do not replace uncertain with the model’s closing label solely to improve agreement.

### episode-000070

Inspected 1–6 s. Frozen cause: `longitudinal_closing`. Review: `model_failure_type_error`.

At 4–6 s, ego is in lane 3 and relative x to vehicle-0001 falls 13.364→6.906→5.002 m. Both are crashed at 6 s. Minimum ego speed across the complete episode is 12.923 m/s, far above the frozen stalled threshold of 1 m/s for 5 s. Tools’ stalled label and both LLMs’ sustained_low_speed cause are unsupported. Closing is supported after the lane entry.

### episode-000127

Inspected 1–6 s. Frozen cause: `longitudinal_closing`. Review: `cause_agrees_evidence_misses`.

Ego stays in lane 0 during 4–6 s. Relative x to slower vehicle-0001 falls 18.006→8.439→5.000 m. All methods match closing, but both LLM evidence intervals precede the frozen 4–6 s window.

### episode-000027

Inspected 5–10 s. Frozen cause: `longitudinal_closing`. Review: `reference_supported_with_alternative`.

During 8–9 s ego and vehicle-0001 occupy lane 1, relative x falls 15.492→5.625 m, with ego 29.971 versus target 20.029 m/s at 9 s. The final leftward motion accompanies collision at 10 s. Closing is supported before that motion; lateral contribution remains possible. Both LLMs match cause but cite early intervals.

### episode-000011

Inspected 3–8 s. Frozen cause: `longitudinal_closing`. Review: `cause_agrees_evidence_misses`.

During 3–8 s both vehicles remain near y=0 m; relative x to vehicle-0000 falls 43.423→36.191→26.916→17.175→7.292→5.000 m. All methods match closing. Rules reproduce the reference 3–8 s interval; both LLMs cite 1–2 s.

### episode-000177

Inspected 3–8 s. Frozen cause: `uncertain`. Review: `primary_factor_unresolved`.

Ego enters lane 0 during 6–7 s toward slower vehicle-0001; relative x falls 21.099→11.882→5.008 m over 6–8 s. Lane entry and closing are both supported. The model’s closing interpretation is plausible, but does not resolve the reference’s primary-factor uncertainty.

### episode-000159

Inspected 4–9 s. Frozen cause: `ego_lane_change_conflict`. Review: `reference_supported`.

At 8 s ego is at y=0 m, vehicle-0001 at y=4 m and only 1.433 m ahead longitudinally. Ego moves toward that lane by 9 s and both are crashed. This supports lateral conflict rather than same-lane following alone. Both LLMs return closing and early evidence. Target lateral motion at the collision sample prevents a claim of exclusive ego causation.

## Reference limitations and next work

Retain the frozen results. Uncertain cases 000190, 000056 and 000177 still need human adjudication; plausible alternatives are not established model corrections. The guide also needs a prospective, consistently applied policy for lane entry followed by closing (including 000062, 000070 and 000027). That work belongs to a new reference version and future evaluation, not retroactive rescoring of this run.

The tool protocol, one-second query budget, prompt design and small local model may affect these results; the present ablation cannot isolate which is responsible. Any future changes require a new protocol version and fresh evaluation data. Do not tune on these ten cases and report the same split as unseen.

Results combine eight preserved checkpoints and 22 recovered runs. Per-run means exclude warmups and unknown interrupted, unsaved work. API fees are zero; hardware and electricity costs were not measured. This remains an exploratory comparison against previously exposed AI-assisted reference labels, not completion of the independent gold-label protocol in #10.

For #11 review, link the results table and confusion matrices in [README.md](README.md), this analysis and the [structured record](disagreement-review.json). Acceptance and closure remain subject to review of the documented limitations.
