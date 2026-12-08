# A2 failure labelling guide v0.1

## Purpose and unit

One human rater labels at least 20 complete failed episodes from the A1
collection. Each annotation describes one focal failure event and its
supporting evidence. These labels are a human reference, not proven
ground truth or a determination of legal fault.

## Failure types and focal event

Read the recorded states without viewing the collector's automatic
failure labels or previous human annotations.

Use the DAT-002 definitions: collision, off_road, near_miss, and stalled.
Record all failure types supported by the inspected evidence window.

Choose the first recorded collision as the focal event if one occurs.
Otherwise choose the earliest recorded event meeting a DAT-002 definition.
For simultaneous events, use this tie-break order:
collision, off_road, near_miss, stalled.

Record the focal event's type, step index, and simulation time.
If the episode cannot be assessed from the available records, mark it
unassessable and explain why; do not invent a label.

## Evidence window

Start with the interval from 5 seconds before to 2 seconds after the
focal event, clipped to the episode's recorded time range.
For stalled, include the full low-speed interval needed by DAT-002.

Expand backwards when needed to inspect an earlier manoeuvre or interaction.
Record the final start and end times and explain any expansion.
Cite step indices, entity IDs, and observed changes in position, velocity,
lane, or action. Inspect the full episode when the initial window is unclear.

The logs contain sampled states. Do not claim the exact contact instant
or an unrecorded event between samples.

## Primary contributing factor vocabulary

Choose one primary factor supported by the evidence:

| Factor                      | Operational meaning                                                                                                |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| longitudinal_closing        | Ego closes on a vehicle ahead while the recorded gap decreases, without enough slowing to prevent the focal event. |
| ego_lane_change_conflict    | Ego's recorded lateral manoeuvre brings it into conflict with another vehicle or a road object.                    |
| other_vehicle_path_conflict | Another vehicle's recorded manoeuvre brings its path into conflict with ego's path.                                |
| road_boundary_conflict      | Ego's recorded path reaches a road boundary or static obstacle, with evidence linking this to the focal event.     |
| sustained_low_speed         | Sustained low ego speed is observable, but the logs do not establish a more specific contributing interaction.     |
| uncertain                   | Evidence is insufficient or multiple explanations remain equally plausible.                                        |

These are observational contributing factors, not proven root causes.
An issued lane-change action alone does not establish that a lane change occurred.

## Ambiguity and confidence

Record one primary factor and optionally alternative factors.
If two explanations are equally supported, choose uncertain as the primary
factor, list both alternatives, and explain the ambiguity.

Use confidence high, medium, or low to describe evidence strength.
Write a short rationale separating observed facts from interpretation.
Do not infer intent, attention, perception failure, or legal responsibility.

## Triggering conditions and simulator limits

Describe observable conditions such as a closing gap, adjacent traffic,
a lane-change interaction, or a road object.

For this collection, full simulator vehicle states are logged.
A vehicle missing from a limited policy observation is not evidence of
physical occlusion. Do not label sensor occlusion, glare, weather-related
perception degradation, or sensor malfunction without an explicit model
and supporting records. Record unsupported conditions as not assessed.

## Blind repeat and agreement

Freeze the guide and first-pass labels before the repeat.
Select 10 assessable episodes in advance using a recorded sampling seed.
At least 24 hours after the first pass is completed, the same rater labels
those episodes again in a shuffled order without seeing earlier answers
or automatic failure labels.

Report unweighted Cohen's kappa separately for focal failure type and
primary contributing factor, matching episodes by ID:
kappa = (observed agreement - expected agreement) / (1 - expected agreement).

Also report sample size, raw agreement, category counts, and disagreements.
If expected agreement equals 1, report kappa as undefined.
State explicitly that this is one-rater repeat agreement on 10 episodes,
not agreement between independent raters or proof of label correctness.
Preserve both passes unchanged.

## Separation from agent inputs

Keep human labels and repeat labels separate from agent input files.
Build agent inputs with an explicit allow-list of observable log fields.
Exclude automatic failure labels, failure summaries, human factors,
rationales, confidence, and annotation-selected evidence windows.

The agent must not use gold labels through prompts, retrieval, or tools.
Keep evaluation labels out of prompt examples and prompt tuning.
