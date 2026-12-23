# Getting started

## Install

```bash
pip install experimentation-toolkit            # the statistics, Python 3.12+
pip install "experimentation-toolkit[agent]"   # plus the MCP server experimentation-toolkit-mcp
```

In Claude Code, add the four skills and the MCP server as one plugin:

```text
/plugin marketplace add datenwissenschaften/experimentation-toolkit
/plugin install experimentation-toolkit@experimentation-toolkit
```

Other MCP clients start the server over stdio: `uvx --from "experimentation-toolkit[agent]" experimentation-toolkit-mcp`.

## Run one experiment

### 1. Assign units

A unit, such as a visit, always lands in the same arm. Nothing is stored:

```python
from experimentation_toolkit import hashed_variant

arm = hashed_variant(
    experiment="arcade_button_r1", variants=["current", "play_now"], unit="visit-1234"
)
```

Can't split by user, as on a live stream? `switchback_block` and `switchback_variant` assign whole time blocks.

### 2. Size the test

```python
from experimentation_toolkit import proportion_sample_size

size = proportion_sample_size(
    baseline_rate=0.20,
    minimum_detectable_effect=0.10,
    mde_type="relative",
    alpha=0.05,
    power=0.8,
    allocation_ratio=1.0,
    alternative="two-sided",
)
print(size.control_sample_size, size.treatment_sample_size)
```

When tests compete for traffic, `plan_portfolio` picks which run together (see [Concepts](concepts.md#plan)).

### 3. Judge and explain

`judge_experiment` turns the metrics and a sample ratio check into one verdict. `explain_verdict` writes it up. The README has the [full example and its output](https://github.com/datenwissenschaften/experimentation-toolkit#judge-and-explain-a-test).

### 4. Watch a deploy for harm

A deploy can't be randomized, so compare before and after, one look per new observation:

```python
from experimentation_toolkit import Direction, detect_harm

harm = detect_harm(
    before=[152, 148, 155, 149, 151, 147, 153, 150],
    after=[96, 88, 92, 90],
    maximum_after=24,
    better=Direction.HIGHER,
    alpha=0.05,
    spending="obrien-fleming",
    metric_name="frames_saved_per_hour",
)
print(harm.harmed, harm.detected_after)  # True 3: harm showed after three hours
```

## Let an agent run the loop

With the plugin installed, ask Claude Code "draft a challenger for the arcade button" or "has the music test a winner?". The skills call the MCP tools `size_experiment`, `plan_experiments`, `judge_experiment` and `explain_result`. They never declare a winner the verdict does not name.
