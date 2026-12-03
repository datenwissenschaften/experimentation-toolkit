"""Raw metric data an agent sends to be judged."""

from typing import Annotated, Literal

from pydantic import Field

from experimentation_toolkit.analysis import analyze_continuous, analyze_proportion
from experimentation_toolkit.decision.models import MetricEvidence
from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.models.enums import AlternativeHypothesis, Direction


class ProportionMetricData(ToolkitModel):
    """Counts of a rate metric, such as plays out of visits."""

    kind: Literal["proportion"]
    name: str = Field(min_length=1)
    better: Direction
    primary: bool
    control_successes: int = Field(ge=0)
    control_total: int = Field(ge=0)
    treatment_successes: int = Field(ge=0)
    treatment_total: int = Field(ge=0)


class ContinuousMetricData(ToolkitModel):
    """Observations of a continuous metric, such as views per Short."""

    kind: Literal["continuous"]
    name: str = Field(min_length=1)
    better: Direction
    primary: bool
    control: tuple[float, ...]
    treatment: tuple[float, ...]


MetricData = Annotated[ProportionMetricData | ContinuousMetricData, Field(discriminator="kind")]


def _sizes(metric: MetricData) -> tuple[int, int]:
    if isinstance(metric, ProportionMetricData):
        return metric.control_total, metric.treatment_total
    return len(metric.control), len(metric.treatment)


def evidence(
    metric: MetricData, *, minimum_per_arm: int, confidence_level: float
) -> MetricEvidence:
    """Analyse a metric two-sided, or leave it unanalysed below the minimum sample."""
    if min(_sizes(metric)) < minimum_per_arm:
        return MetricEvidence(
            name=metric.name, better=metric.better, primary=metric.primary, result=None
        )
    if isinstance(metric, ProportionMetricData):
        result = analyze_proportion(
            control_successes=metric.control_successes,
            control_total=metric.control_total,
            treatment_successes=metric.treatment_successes,
            treatment_total=metric.treatment_total,
            confidence_level=confidence_level,
            alternative=AlternativeHypothesis.TWO_SIDED,
            metric_name=metric.name,
        )
    else:
        result = analyze_continuous(
            control=metric.control,
            treatment=metric.treatment,
            confidence_level=confidence_level,
            alternative=AlternativeHypothesis.TWO_SIDED,
            nonfinite_policy="raise",
            metric_name=metric.name,
        )
    return MetricEvidence(
        name=metric.name, better=metric.better, primary=metric.primary, result=result
    )
