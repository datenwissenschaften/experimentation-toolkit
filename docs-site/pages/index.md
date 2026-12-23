# experimentation-toolkit

![A robot holds up cartridges A and B; the scoreboard crowns A, A ships through the door and B goes to recycling](https://raw.githubusercontent.com/datenwissenschaften/experimentation-toolkit/main/assets/banner.webp)

**Agents propose, statistics decide, winners ship.**

Let AI agents run your A/B tests and still trust the winner.

- **Defensible verdicts.** A sample ratio gate, multiple-testing correction and guardrail vetoes. The same data always gives the same decision.
- **More tests on the same traffic.** A portfolio planner runs together only the tests that can decide in time.
- **No invented numbers.** The library never calls an LLM. Agents draft; the statistics decide and word the result.
- **Agent-ready.** An MCP server and four Claude Code skills cover every step from challenger to merged winner.

It decides the experiments of [RetroSpeedLab](retrospeedlab.md), a game studio run by AI agents.

## Quickstart

```bash
pip install experimentation-toolkit
```

```python
from experimentation_toolkit import analyze_proportion

result = analyze_proportion(
    control_successes=2_600,
    control_total=5_000,
    treatment_successes=2_850,
    treatment_total=5_000,
    confidence_level=0.95,
    alternative="two-sided",
    metric_name="kept_rate",
)
print(result.absolute_effect, result.p_value)
```

Next: [Getting started](getting-started.md) runs one experiment end to end. [Concepts](concepts.md) explains how a verdict is reached.
