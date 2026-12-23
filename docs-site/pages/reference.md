# API reference

Every part in the workshop, generated from the code.

Everything below imports from the top-level package, e.g. `from experimentation_toolkit import judge_experiment`. Keyword arguments are required unless a default is shown.

## Assignment

::: experimentation_toolkit.assignment
    options:
      show_root_heading: false
      heading_level: 3

## Planning

::: experimentation_toolkit.power
    options:
      show_root_heading: false
      heading_level: 3

::: experimentation_toolkit.planning
    options:
      show_root_heading: false
      heading_level: 3

## Analysis

::: experimentation_toolkit.analysis
    options:
      show_root_heading: false
      heading_level: 3

::: experimentation_toolkit.diagnostics
    options:
      show_root_heading: false
      heading_level: 3

::: experimentation_toolkit.multiple_testing
    options:
      show_root_heading: false
      heading_level: 3

## Decision

::: experimentation_toolkit.decision
    options:
      show_root_heading: false
      heading_level: 3

::: experimentation_toolkit.explain
    options:
      show_root_heading: false
      heading_level: 3

## Sequential

::: experimentation_toolkit.sequential
    options:
      show_root_heading: false
      heading_level: 3

## Bandit

::: experimentation_toolkit.bandit
    options:
      show_root_heading: false
      heading_level: 3

::: experimentation_toolkit.bandit.apportion.apportion
    options:
      heading_level: 3
      show_root_full_path: false

## Models

::: experimentation_toolkit.models
    options:
      show_root_heading: false
      heading_level: 3

## MCP tools

`experimentation-toolkit-mcp` (extra `agent`) serves these read-only tools over stdio:

| Tool | Does | Library call |
| --- | --- | --- |
| `size_experiment` | Exposures per arm for a two-sided, evenly split test of a rate | `proportion_sample_size` |
| `plan_experiments` | Which experiments run per surface, at which alpha, and which queue | `plan_portfolio` |
| `judge_experiment` | Verdict from raw counts or observations: sample ratio check, corrected metrics, guardrail veto | `check_sample_ratio_mismatch`, `judge_experiment` |
| `explain_result` | Stakeholder explanation of a verdict | `explain_verdict` |
