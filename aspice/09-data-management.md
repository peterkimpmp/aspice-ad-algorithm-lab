# ML data management (SUP.11)

<!-- S4. Data sources and licences (copy from docs/datasets-and-licenses.md),
     lifecycle status of each data set (raw → curated → split → frozen),
     quality checks, and how you looked for bias across ODD slices. -->

| Data set                          | Source / licence                                              | Status                                                                                          | Quality checks                                                                    | Bias check                                                                                                                 |
| --------------------------------- | ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| A1 highway and merge episode logs | Generated locally using HighwayEnv (MIT); no external dataset | Collected: 200 complete episodes; raw logs retained locally under outputs/triage-acceptance-01/ | Schema validation, step/summary counts, deterministic replay, failure-label tests | Report counts by environment, seed, and failure type; simple-policy simulation is not representative of real-world driving |

## Collection scope

Use highway-v0 and merge-v1 with one controlled ego vehicle.
Record successful and failed episodes using a documented simple policy.
Keep raw logs out of Git; commit the collector, tests, schema, and aggregate evidence.
Record the simulator source and licence in docs/datasets-and-licenses.md.

### DAT-001 — Episode log schema and reproducibility

Derived from: SYS-001

The collector shall write UTF-8 JSON Lines files under outputs/.
Each line shall contain one valid JSON object.
Use schema_version "0.1"; use null for unavailable values.
NaN and Infinity are not permitted.

Record types:

- episode_start: exactly one after reset, before the first action.
- step: exactly one for each completed env.step(action).
- episode_summary: exactly one when the episode ends or collection aborts.

A step means one environment action step, not one internal physics update.
Store the initial state in episode_start and the post-action state in each
step record. The preceding state and selected action define the transition.

#### Record schema

| Record          | Fields                                                | Meaning / units                                                              |
| --------------- | ----------------------------------------------------- | ---------------------------------------------------------------------------- |
| All             | schema_version, record_type, episode_id, env_id       | Strings; episode_id is unique within the collection                          |
| episode_start   | episode_seed, policy_seed, policy_name, policy_config | Seeds and complete policy settings                                           |
| episode_start   | env_config, action_mapping, max_steps                 | Effective environment settings, action meanings, collector step limit        |
| episode_start   | software_versions, platform, git_commit, git_dirty    | Python and package versions, OS/architecture, code revision and dirty status |
| episode_start   | taxonomy_version, failure_config                      | Classification version and thresholds                                        |
| episode_start   | time_s, ego, neighbours, road_objects                 | Initial simulation time and world state                                      |
| step            | step_index, time_s, dt_s                              | Index starts at 1; simulation time and elapsed time in seconds               |
| step            | action_id, action_name, reward                        | Selected discrete action and resulting reward                                |
| step            | ego, neighbours, road_objects                         | Post-action world state                                                      |
| step            | terminated, truncated                                 | Environment flags; neither flag alone means failure                          |
| step            | min_ttc_s, ttc_target_id, failure_labels              | TTC result, associated vehicle, and labels observed at this step             |
| episode_summary | steps, duration_s, total_reward                       | Completed steps, simulated seconds, accumulated reward                       |
| episode_summary | terminated, truncated, end_reason                     | Final flags and explicit reason for stopping                                 |
| episode_summary | failed, failure_labels, first_failure_step            | Union of observed failure labels; initial-state failure uses step 0          |
| episode_summary | min_ttc_s, complete, error                            | Episode minimum valid TTC; collection completeness and any error             |

#### Vehicle and road-object schema

Record all other vehicles present in the environment as neighbours,
rather than only the vehicles included in the policy observation.
Assign stable IDs within each episode; do not use Python memory addresses.

| Entity      | Fields                                                             | Units / meaning                                                     |
| ----------- | ------------------------------------------------------------------ | ------------------------------------------------------------------- |
| Vehicle     | entity_id, position_m, velocity_mps                                | Stable ID; world-frame [x, y] and [vx, vy]                          |
| Vehicle     | speed_mps, heading_rad, length_m, width_m                          | Speed, heading, and vehicle dimensions                              |
| Vehicle     | lane_index, on_road, crashed                                       | Lane [from_node, to_node, lane_number] and state flags              |
| Ego         | steering_rad, acceleration_mps2                                    | Low-level control values at the recorded instant, not step averages |
| Road object | entity_id, object_type, position_m, heading_rad, length_m, width_m | Static-object geometry in the same world frame                      |

Positions and velocities shall use the simulator's unnormalised world frame,
not the normalised policy observation. Heading is measured from world +x;
its direction vector is [cos(heading), sin(heading)].
Road lane identifiers are topology labels, not global lane numbers.

#### Reproduction and quality checks

- Record versions of Python, highway-env, gymnasium, numpy, and other
  runtime dependencies; preserve a dependency snapshot with the collection.
- Record environment and policy seeds separately and seed all policy randomness.
- Collect PR acceptance evidence from committed code with git_dirty=false.
- Replay selected episodes in the same software environment and compare
  actions, states, flags, and labels; exclude wall-clock metadata and paths.
- Check required fields, finite numbers, unique episode IDs, stable entity IDs,
  step ordering, and agreement between step records and summaries.
- Mark collection errors as complete=false with an error description.
  Exclude incomplete episodes from the accepted failure count.

### DAT-002 — Failure taxonomy v0

Derived from: SYS-001

Taxonomy version "0.1" shall use the four labels below.
These are operational event labels, not claims about root cause or legal fault.
An episode is failed if at least one label is observed in its initial state
or recorded steps.

| Label     | Definition                                                                                                      |
| --------- | --------------------------------------------------------------------------------------------------------------- |
| collision | The ego vehicle has crashed=true, including vehicle or obstacle collisions; collision direction is not inferred |
| off_road  | The ego vehicle has on_road=false at a recorded state                                                           |
| near_miss | At a non-collision recorded state, the minimum valid same-lane forward TTC satisfies 0 < TTC < 1.5 s            |
| stalled   | While on-road and not crashed, ego speed remains below 1.0 m/s for at least 5.0 consecutive simulated seconds   |

The thresholds are initial lab choices, not validated safety standards.
Record them in failure_config and revise them explicitly if the definition changes.

#### TTC definition and limitations

For each other vehicle with the same lane_index as the ego vehicle,
project relative position onto the ego heading direction.

Let:

- d be the projected centre-to-centre distance, in metres.
- gap = d - (ego_length + other_length) / 2.
- closing_speed be the ego velocity minus the other velocity,
  projected onto the ego heading direction, in m/s.

A TTC candidate is valid only when d > 0, gap > 0,
and closing_speed > 1e-6 m/s.
Then TTC = gap / closing_speed.
Use the minimum valid candidate; otherwise store null and a null target ID.

This is a longitudinal approximation. It does not cover cross-lane conflicts,
all merge conflicts, curved-road geometry, or events between recorded steps.
Non-positive gaps are not assigned an invented TTC; collision detection
remains a separate simulator signal.

#### Episode outcome and counting

- Labels may overlap. Retain every observed label in the episode summary.
- Count each failed episode once in the total failed count.
- Count each episode at most once per label; per-label counts may therefore
  sum to more than the total failed count.
- A highway duration limit is not itself a failure.
- For merge-v1, passing x > 370 m is normal completion unless a failure
  label occurred during the episode.
- terminated=true or truncated=true alone is not a failure.
- A collector max_steps stop without an environment end is incomplete;
  report it separately and exclude it from acceptance counts.
- Runtime errors are collection errors, not driving-failure labels.

#### Planned verification

- Test each label using controlled states and threshold-boundary cases.
- Test overlapping labels and distinct-episode counting.
- Test normal time-limit and merge-completion cases.
- Test TTC with no leader, a receding leader, and invalid/non-positive gaps.
- Collect both environments and report complete episodes and failures
  by environment and label, with at least 20 distinct complete failed episodes.
- Report incomplete runs and observed coverage limitations alongside results.

## A1 acceptance collection evidence

- Collector commit: `f8c3ed1b106b79695fb821c7de03272365501fca`
- Working tree at collection: clean (`git_dirty=false`)
- Policy: seeded uniform random actions
- Environment versions: `highway-v0`, `merge-v1`
- Packages: highway-env 1.12.2, gymnasium 1.4.0
- Full runtime versions and configuration are recorded in local logs.
- Output: `outputs/triage-acceptance-01/` (git-ignored)

### Collection command

```bash
python -m adlab.triage.collect --episodes 200 --seed 0 --output outputs/triage-acceptance-01
```

Run from the repository root with the simulation dependencies installed.
Use a new output directory when repeating the command; existing logs
are not overwritten.

### Results

| Environment | Complete | Incomplete | Failed episodes | Collision | Near miss | Off-road | Stalled |
| ----------- | -------- | ---------- | --------------- | --------- | --------- | -------- | ------- |
| highway-v0  | 100      | 0          | 99              | 95        | 73        | 0        | 0       |
| merge-v1    | 100      | 0          | 88              | 81        | 68        | 0        | 0       |
| Total       | 200      | 0          | 187             | 176       | 141       | 0        | 0       |

The minimum of 20 distinct complete failed episodes was met.
Labels overlap; each episode is counted once in the failed-episode total
and at most once per label.

### Verification and limitations

- Local suite: 49 tests passed; Ruff passed; strict traceability check passed.
- Replay tests compared complete records from two runs with seed 0
  for each environment in the same installed software environment.
  All 200 collected episodes were not individually replay-verified.
- Initial and post-action states are sampled at the environment-step rate;
  transient events between samples may be missed.
- TTC is a same-lane longitudinal approximation and does not cover all
  merging or cross-lane conflicts.
- Off-road and stalled labels have unit-test coverage but were not observed
  in this collection.
- These results describe a random-policy collection, not driving-model
  performance or real-world failure rates.
- Highway uses even episode seeds and merge uses odd episode seeds
  in this collection; this is not a paired comparison between environments.
