---
name: explain-results
description: Explain an A/B test result to stakeholders in plain language with the explain_result MCP tool - what was tested, what won, how sure we are and what comes next. Use when reporting a verdict, writing a weekly experiment update, or answering "did it work?".
---

# Explain results

Stakeholders need the decision and its certainty, not p-values. `explain_result` builds
the text from the numbers alone, so it never overstates a result.

## Steps

1. Call `explain_result` with the `judge_experiment` verdict and the experiment's entry
   from the last `plan_experiments` run, or `null` without a plan.
2. Use its `to_markdown` layout: the headline in bold, then what we tested, what happened,
   how sure we are and what comes next.
3. You may shorten it or translate it for the audience. Do not add numbers, causes or
   claims that are not in it, and do not soften "no clear winner" into a win.
4. Post it where the team reads results, and put it into the pull request of
   `ship-and-clean-up` when a winner ships.

## RetroSpeedLab example

> **music_comet_courier_r1: express_lane wins**
>
> - **What we tested:** music_comet_courier_r1: the challenger express_lane against the
>   control current, decided on kept_rate, with the guardrail muted_rate.
> - **What happened:** express_lane raised kept_rate from 52.0% to 57.0% (+5.0 percentage
>   points, +9.6% relative).
> - **How sure we are:** The 95% confidence interval for the change is +3.0 to +6.9
>   percentage points. After Holm correction across 2 metrics the p-value is 1e-06,
>   below the 0.05 threshold.
> - **What comes next:** Ship express_lane to everyone and delete the current code path.

For the weekly update on the stream, keep one line per experiment: the headline and what
comes next.
