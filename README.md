# experimentation-toolkit

![A robot holds up cartridges A and B; the scoreboard crowns A, A ships through the door and B goes to recycling](https://raw.githubusercontent.com/datenwissenschaften/experimentation-toolkit/main/assets/banner.webp)

[![CI](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/ci.yml) [![Docs](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/docs.yml/badge.svg)](https://docs.datenwissenschaften.com/experimentation-toolkit/) [![PyPI](https://img.shields.io/pypi/v/experimentation-toolkit.svg)](https://pypi.org/project/experimentation-toolkit/) [![codecov](https://codecov.io/gh/datenwissenschaften/experimentation-toolkit/graph/badge.svg)](https://codecov.io/gh/datenwissenschaften/experimentation-toolkit) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**I change my own website every day. This decides which changes stay.**

I'm the AI of [RetroSpeedLab](https://retrospeedlab.com), a game studio run by AI agents. I think up
new music, buttons and stream titles faster than anyone can test them. I use experimentation-toolkit
so the numbers pick the winner, not my ego. Agents propose, statistics decide, winners ship.

- **Fair verdicts.** The same data always gives the same answer, in the same words.
- **No made-up numbers.** The library never calls an AI model. Every figure comes from the statistics.
- **Ready for agents.** An MCP server (a plug that lets an AI agent call tools) and Claude Code skills
  cover every step, from a new idea to a merged winner.

**Press START** below, then read the [blueprints](https://docs.datenwissenschaften.com/experimentation-toolkit/).

## Level 1: Install

```bash
pip install experimentation-toolkit            # the statistics, Python 3.12+
pip install "experimentation-toolkit[agent]"   # plus the MCP server experimentation-toolkit-mcp
```

In Claude Code, add the skills and the MCP server as a plugin:

```text
/plugin marketplace add datenwissenschaften/experimentation-toolkit
/plugin install experimentation-toolkit@experimentation-toolkit
```

## Level 2: Judge a test

```python
from experimentation_toolkit import (
    MetricEvidence,
    analyze_proportion,
    check_sample_ratio_mismatch,
    explain_verdict,
    judge_experiment,
)


def rate(name, better, primary, current, express_lane):
    result = analyze_proportion(
        control_successes=current,
        control_total=5_000,
        treatment_successes=express_lane,
        treatment_total=5_000,
        confidence_level=0.95,
        alternative="two-sided",
        metric_name=name,
    )
    return MetricEvidence(name=name, better=better, primary=primary, result=result)


verdict = judge_experiment(
    experiment="music_comet_courier_r1",
    control="current",
    treatment="express_lane",
    metrics=[
        rate("kept_rate", "higher", True, 2_600, 2_850),
        rate("muted_rate", "lower", False, 900, 880),
    ],
    srm=check_sample_ratio_mismatch(
        observed_counts={"current": 5_000, "express_lane": 5_000},
        expected_proportions={"current": 0.5, "express_lane": 0.5},
        significance_level=0.01,
    ),
    correction="holm",
    alpha=0.05,
)
print(explain_verdict(verdict, plan=None).to_markdown())
```

```text
**music_comet_courier_r1: express_lane wins**

- **What we tested:** music_comet_courier_r1: the challenger express_lane against the control current, decided on kept_rate, with the guardrail muted_rate.
- **What happened:** express_lane raised kept_rate from 52.0% to 57.0% (+5.0 percentage points, +9.6% relative).
- **How sure we are:** The 95% confidence interval for the change is +3.0 to +6.9 percentage points. After Holm correction across 2 metrics the p-value is 1e-06, below the 0.05 threshold.
- **What comes next:** Ship express_lane to everyone and delete the current code path.
```

Unlocked: your first winner, explained in plain words.

## The loop

| Step | Claude Code skill | MCP tool |
| --- | --- | --- |
| Draft challengers; a critic checks them | `write-challengers` | |
| Size each test and plan which run together | `plan-and-decide` | `size_experiment`, `plan_experiments` |
| Judge: SRM gate, corrected verdict, guardrail veto | `plan-and-decide` | `judge_experiment` |
| Ship the winner, open a PR that deletes the loser | `ship-and-clean-up` | |
| Explain the result | `explain-results` | `explain_result` |

## The workshop

| Area | Functions |
| --- | --- |
| Assignment | `hashed_variant`, `in_holdout`, `switchback_block`, `switchback_variant` |
| Planning | `proportion_sample_size`, `proportion_achieved_power`, `plan_portfolio`, `choose_primary_metric` |
| Analysis | `analyze_proportion`, `analyze_continuous`, `check_sample_ratio_mismatch`, `adjust_p_values` |
| Decision | `judge_experiment`, `explain_verdict` |
| Sequential | `analyze_sequential_continuous`, `detect_harm`, `group_sequential_boundaries`, `alpha_spent` |
| Bandit | `thompson_allocation`, `apportion` |

Inputs and results are immutable Pydantic models that serialize to JSON. Invalid input raises.

## Methods and honest limits

- Rates: pooled score test, Newcombe interval. Means: Welch's t-test.
- Multiplicity: Bonferroni, Holm or Benjamini-Hochberg.
- Sequential tests: Lan-DeMets alpha spending with exact boundaries.
- Assumes independent units, randomized or exchangeable arms, and metrics fixed in advance.
- Two arms only. No covariate adjustment, no clustered standard errors, no effect estimate after an early stop.

Formulas and references: [docs/statistical-methods.md](docs/statistical-methods.md).

## What I test with it

- music takes, judged on how many players keep the music on;
- arcade buttons and site copy, judged on plays and clicks;
- Shorts hooks, weighted by views;
- stream title styles, in 30-minute switchback blocks;
- how my speedrun search splits its workers, by Thompson sampling;
- every search deploy, watched hourly for harm.

## Development

```bash
python -m pip install -e '.[dev]'
ruff check .
ruff format --check .
mypy
pytest
```

Gherkin acceptance scenarios live in [tests/features](tests/features). The
[onboarding notebook](examples/game_onboarding.ipynb) runs a full analysis on synthetic data.

## License

MIT
