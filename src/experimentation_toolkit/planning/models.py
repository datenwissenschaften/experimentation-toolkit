"""Inputs and results of portfolio planning."""

from pydantic import AwareDatetime, Field, model_validator

from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.models.enums import ExperimentStatus, MetricType


class Baseline(ToolkitModel):
    """The pooled mean and standard deviation of a metric so far."""

    mean: float
    standard_deviation: float = Field(ge=0.0)


class CandidateMetric(ToolkitModel):
    """A metric that could decide an experiment."""

    name: str = Field(min_length=1)
    metric_type: MetricType
    baseline: Baseline | None = Field(description="Null until the metric has data")


class PrimaryMetric(ToolkitModel):
    """The metric that decides an experiment, and since when it does."""

    metric: str = Field(min_length=1)
    since: AwareDatetime


class ExperimentCandidate(ToolkitModel):
    """An experiment competing for its surface's traffic and alpha."""

    name: str = Field(min_length=1)
    surface: str = Field(min_length=1, description="Experiments on a surface share its alpha")
    exposures_per_arm_per_week: float = Field(ge=0.0)
    gathered_per_arm: int = Field(ge=0, description="Exposures in the smaller arm so far")
    minimum_per_arm: int = Field(ge=1)
    metrics: tuple[CandidateMetric, ...] = Field(min_length=1)
    primary: PrimaryMetric | None = Field(description="The choice of the last plan, or null")
    winner: str | None = Field(description="The decided winner, or null while undecided")

    @model_validator(mode="after")
    def validate_unique_metrics(self) -> "ExperimentCandidate":
        names = [metric.name for metric in self.metrics]
        if len(names) != len(set(names)):
            raise ValueError("metric names must be unique within an experiment")
        return self


class PlanAssumptions(ToolkitModel):
    """The design every experiment in a portfolio is sized for."""

    alpha: float = Field(gt=0.0, lt=1.0, description="Family-wise alpha shared per surface")
    power: float = Field(gt=0.5, lt=1.0)
    minimum_effect: float = Field(gt=0.0, description="Relative effect worth detecting")
    horizon_weeks: float = Field(gt=0.0, description="Concurrent experiments must decide by then")
    window_weeks: float = Field(gt=0.0, description="Data older than the window is dropped")
    switch_speedup: float = Field(gt=1.0, description="Speedup needed to change a primary")

    @model_validator(mode="after")
    def validate_horizon_in_window(self) -> "PlanAssumptions":
        if self.horizon_weeks > self.window_weeks:
            raise ValueError("an experiment must decide within its data window")
        return self


class MetricSizing(ToolkitModel):
    """Sample size and time a metric needs at the full alpha."""

    metric: str
    needed_per_arm: int | None = Field(description="Null when the effect is undetectable")
    weeks_of_data: float | None = Field(description="Null when no traffic can reach it")


class PlannedExperiment(ToolkitModel):
    """One experiment's place in the plan."""

    name: str
    surface: str
    status: ExperimentStatus
    primary: PrimaryMetric
    sizings: tuple[MetricSizing, ...]
    alpha: float = Field(gt=0.0, lt=1.0)
    exposures_per_week: float = Field(ge=0.0)
    gathered_per_arm: int = Field(ge=0)
    needed_per_arm: int | None
    weeks_to_decision: float | None = Field(
        description="Remaining weeks, or null when it cannot decide within the window"
    )


class PortfolioPlan(ToolkitModel):
    """Which experiments run, at which alpha, and which wait."""

    assumptions: PlanAssumptions
    computed_at: AwareDatetime
    experiments: tuple[PlannedExperiment, ...]
