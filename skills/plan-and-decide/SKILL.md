---
name: plan-and-decide
description: Size, plan and judge A/B tests with the experimentation-toolkit MCP tools (size_experiment, plan_experiments, judge_experiment). Use when a test is about to start, when planning which experiments run together, and whenever someone asks whether a running test has a winner.
---

# Plan and decide

The verdict comes from the tools, never from reading a dashboard. Do not call a winner the
`judge_experiment` verdict does not name, and do not stop a test early because it looks
good.

## Before a test starts

Call `size_experiment` with the current rate, the smallest relative lift worth shipping,
`alpha` and `power`. If the visits per arm exceed what the surface gets in the planning
horizon, test a bolder challenger instead of a longer test.

## Every planning run

Call `plan_experiments` with every experiment of every surface, the shared assumptions and
the current time:

- `exposures_per_arm_per_week` and `gathered_per_arm` from the last window of data;
- each candidate metric with its pooled `mean` and `standard_deviation`, or a null baseline;
- last plan's `primary`, so the primary metric only changes for a much faster decision;
- `winner` once a test is decided.

Running experiments share their surface's `alpha`; use each one's planned `alpha` when you
judge it. Queued experiments wait; do not start them alongside.

## Judging a running test

Call `judge_experiment` with the raw assignment counts, the planned control share, the
primary metric and its guardrails, the `minimum_per_arm`, `holm` correction, the planned
`alpha` and an `srm_alpha` of 0.01. Then act on the verdict:

| Verdict | Action |
| --- | --- |
| `winner` is the treatment | Hand over to `ship-and-clean-up`. |
| `winner` is the control | Hand over to `ship-and-clean-up` to delete the challenger. |
| `vetoed_by` is not empty | Keep the control; write a challenger without the harm. |
| `sample ratio mismatch` | Stop. Fix assignment or logging, then restart from zero. |
| `not enough data yet`, `no clear change` | Keep running until the plan's `weeks_to_decision`. |

Report every verdict with `explain-results`.

## RetroSpeedLab example

The music round `music_comet_courier_r1` splits Pip Express visits evenly between the
takes `current` and `express_lane`. `kept_rate` is primary, `muted_rate` (lower is better)
and `cleared_rate` are guardrails, and each arm needs 200 visits before it is judged. Music
rounds count game plays, traffic of their own, so the plan runs them on a `music` surface
that never queues behind the site's tests, at the full `alpha` of 0.05. With 5,000 visits
per take and 2,850 against 2,600 kept plays, `judge_experiment` names `express_lane` the
winner.
