# Concepts

The blueprint: how an idea becomes a verdict. Agents do the creative work; the statistics do every calculation and every decision.

## Agents propose, statistics decide

| Step | Who | How |
| --- | --- | --- |
| Draft challengers | Agent | skill `write-challengers`, with a critic pass |
| Size and plan tests | Statistics | `proportion_sample_size`, `plan_portfolio` |
| Judge running tests | Statistics | `check_sample_ratio_mismatch`, `judge_experiment` |
| Ship the winner, delete the loser | Agent | skill `ship-and-clean-up`, one pull request |
| Explain the result | Statistics | `explain_verdict` |

Inputs and results are immutable Pydantic models that serialize to JSON, so agents and code share the same objects. Invalid input raises with a reason; the MCP server passes that reason to the agent.

## Assign

`hashed_variant` maps an experiment and a unit to an arm through an 8-byte BLAKE2b hash: stable, uniform and stateless. `in_holdout` keeps a fixed share of units on the static behaviour. When units can't be split, such as viewers of one live stream, `switchback_block` and `switchback_variant` assign whole time blocks.

## Plan

`plan_portfolio` treats each surface, such as a page or a stream, as one budget of traffic and alpha. Undecided experiments join the running set, most trafficked first, while every running one still decides within the horizon at its Bonferroni share of alpha. The rest queue, with the weeks they would need.

The primary metric is the one that decides soonest. `choose_primary_metric` keeps it until another is `switch_speedup` times faster, so the primary metric doesn't flip with noise.

## Decide

`judge_experiment` reaches one verdict for a two-arm test:

1. **Sample ratio gate.** If the arm counts fail the chi-square check, every metric becomes a *sample ratio mismatch*. The arms are no longer comparable.
2. **One corrected family.** The primary metric and the guardrails are corrected together with Bonferroni, Holm or Benjamini-Hochberg.
3. **Evidence or nothing.** A metric moves only when its adjusted p-value is at most alpha and its confidence interval excludes zero. An arm below its minimum sample is *not enough data yet*.
4. **Primary names the winner, guardrails veto.** Any guardrail that got worse vetoes a treatment win. A `north_star`, the product's goal metric, is the primary metric unless another is marked primary; otherwise it is a guardrail.

Rates use a pooled score test with a Newcombe interval. Means use Welch's t-test.

## Monitor

Daily peeks inflate false alarms. The sequential functions spend alpha over the looks with exact Lan-DeMets O'Brien-Fleming or Pocock type boundaries. `detect_harm` applies this to changes that can't be randomized, such as a deploy: the data before is the control, each new observation after is a look, and the one-sided test points in the harmful direction.

## Allocate

To earn while learning, `thompson_allocation` gives each arm a minimum share plus its posterior probability of the best reward rate. `apportion` turns shares into whole units, such as workers.

## Explain

`explain_verdict` writes what was tested, what happened, how sure we are and what comes next, from the numbers alone. Given the plan, it also says how long a test still needs.

## Methods and limits

Formulas, assumptions and references: [Statistical methods](https://github.com/datenwissenschaften/experimentation-toolkit/blob/main/docs/statistical-methods.md). The analyses assume independent units, randomized or exchangeable arms, and metrics fixed in advance. Two arms only: no covariate adjustment, no clustered standard errors, no effect estimate after an early sequential stop.
