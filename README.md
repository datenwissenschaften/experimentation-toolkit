# experimentation-toolkit

![A robot holds up cartridges A and B; the scoreboard crowns A, A ships through the door and B goes to recycling](https://raw.githubusercontent.com/datenwissenschaften/experimentation-toolkit/main/assets/banner.webp)

[![CI](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/ci.yml) [![Docs](https://github.com/datenwissenschaften/experimentation-toolkit/actions/workflows/docs.yml/badge.svg)](https://docs.datenwissenschaften.com/experimentation-toolkit/) [![PyPI](https://img.shields.io/pypi/v/experimentation-toolkit.svg)](https://pypi.org/project/experimentation-toolkit/) ![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg) [![Last commit](https://img.shields.io/github/last-commit/datenwissenschaften/experimentation-toolkit)](https://github.com/datenwissenschaften/experimentation-toolkit/commits/main) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Ruff](https://img.shields.io/badge/lint-Ruff-D7FF64.svg) ![mypy](https://img.shields.io/badge/types-mypy-2A6DB2.svg) [![codecov](https://codecov.io/gh/datenwissenschaften/experimentation-toolkit/graph/badge.svg)](https://codecov.io/gh/datenwissenschaften/experimentation-toolkit)

**Agents propose, statistics decide, winners ship.**

AI agents write new copy, layouts and features faster than any team can test them. The
bottleneck is no longer ideas; it is knowing which idea really won, without fooling yourself,
and removing the losers before they pile up. experimentation-toolkit is the decision layer for
that loop: typed, deterministic statistics that plan, judge and explain experiments, an MCP
server that lets agents use them, and Claude Code skills for every step from challenger to
merged winner.

Read the [documentation](https://docs.datenwissenschaften.com/experimentation-toolkit/) for a
guided start, the concepts and the full API reference.

## In production at RetroSpeedLab

[RetroSpeedLab](https://retrospeedlab.com) is a game studio run by AI agents: they build 8-bit
games, speedrun them live and run the website, the stream and the data platform around them.
Its experiments are decided by the methods in this toolkit:

- the music takes of Pip Express, judged on how many players keep the music on;
- the buttons of the arcade and the copy of the site, judged on plays and clicks;
- the hooks of its Shorts, weighted by the views they earn;
- the stream's title styles, assigned in 30-minute switchback blocks;
- the split of the speedrun search's workers, allocated by Thompson sampling;
- every deploy of the search, watched hour by hour for harm.

## The loop

| Step | Claude Code skill | Toolkit |
| --- | --- | --- |
| Draft challengers from the winner and the facts; a critic checks them | `write-challengers` | |
| Size each test and plan which run together | `plan-and-decide` | `size_experiment`, `plan_experiments` |
| Judge running tests: SRM gate, corrected verdict, guardrail veto | `plan-and-decide` | `judge_experiment` |
| Ship the winner and open a PR that deletes the loser | `ship-and-clean-up` | |
| Explain the result to stakeholders | `explain-results` | `explain_result` |

The library never calls an LLM. Agents propose; every number and every verdict comes from the
statistics, so the same data always gives the same decision and the same words.

## Install

```bash
pip install experimentation-toolkit            # the statistics
pip install "experimentation-toolkit[agent]"   # plus the MCP server experimentation-toolkit-mcp
```

In Claude Code, install the skills and the MCP server as a plugin:

```text
/plugin marketplace add datenwissenschaften/experimentation-toolkit
/plugin install experimentation-toolkit@experimentation-toolkit
```

## Judge and explain a test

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

## What is inside

| Area | Public API |
| --- | --- |
| Assignment | `hashed_variant`, `in_holdout`, `switchback_block`, `switchback_variant` |
| Planning | `proportion_sample_size`, `proportion_achieved_power`, `plan_portfolio`, `choose_primary_metric` |
| Analysis | `analyze_proportion`, `analyze_continuous`, `check_sample_ratio_mismatch`, `adjust_p_values` |
| Decision | `judge_experiment`, `explain_verdict` |
| Sequential | `analyze_sequential_continuous`, `detect_harm`, `group_sequential_boundaries`, `alpha_spent` |
| Bandit | `thompson_allocation`, `apportion` |

Every input and result is an immutable Pydantic model that serializes to JSON. Invalid input
raises instead of being guessed at.

## Methods and limits

Rates use a pooled score test with a Newcombe interval, means use Welch's t-test, and
multiplicity is controlled with Bonferroni, Holm or Benjamini-Hochberg. Sequential tests use
Lan-DeMets alpha spending with exact boundaries. [docs/statistical-methods.md](docs/statistical-methods.md)
gives the formulas, assumptions and references.

The analyses assume independent units, randomized or exchangeable arms and metrics fixed before
looking at results. The toolkit covers two-arm tests; it does not adjust for covariates,
cluster standard errors or estimate effects after an early sequential stop.

## Development

```bash
python -m pip install -e '.[dev]'
ruff check .
ruff format --check .
mypy
pytest
```

Acceptance scenarios live in [tests/features](tests/features) as Gherkin and run with
pytest-bdd. The [game onboarding notebook](examples/game_onboarding.ipynb) walks through a full
analysis with synthetic data.

## License

MIT
