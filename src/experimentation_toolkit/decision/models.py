"""Inputs and results of an experiment decision."""

from pydantic import Field, model_validator

from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.models.enums import (
    AlternativeHypothesis,
    CorrectionMethod,
    Direction,
    Verdict,
)
from experimentation_toolkit.models.results import AnalysisResult, SRMResult


class MetricEvidence(ToolkitModel):
    """One metric of an experiment: the primary metric or a guardrail."""

    name: str = Field(min_length=1)
    better: Direction
    primary: bool
    result: AnalysisResult | None = Field(
        description="Two-sided analysis, or null while an arm is below its minimum sample"
    )

    @model_validator(mode="after")
    def validate_two_sided(self) -> "MetricEvidence":
        if (
            self.result is not None
            and self.result.alternative is not AlternativeHypothesis.TWO_SIDED
        ):
            raise ValueError("a verdict needs a two-sided analysis to see harm as well as gain")
        return self


class MetricVerdict(ToolkitModel):
    """The decision for one metric after multiple-testing correction."""

    metric: str
    better: Direction
    primary: bool
    verdict: Verdict
    adjusted_p_value: float | None = Field(ge=0.0, le=1.0)
    result: AnalysisResult | None


class ExperimentVerdict(ToolkitModel):
    """The decision for a two-arm experiment."""

    experiment: str = Field(min_length=1)
    control: str = Field(min_length=1)
    treatment: str = Field(min_length=1)
    alpha: float = Field(gt=0.0, lt=1.0)
    correction: CorrectionMethod
    srm: SRMResult | None
    metrics: tuple[MetricVerdict, ...]
    winner: str | None
    vetoed_by: tuple[str, ...] = Field(description="Guardrails that got worse and kept the control")

    @model_validator(mode="after")
    def validate_coherence(self) -> "ExperimentVerdict":
        if sum(metric.primary for metric in self.metrics) != 1:
            raise ValueError("a verdict needs exactly one primary metric")
        if self.winner not in (None, self.control, self.treatment):
            raise ValueError("the winner must be the control, the treatment or null")
        if self.winner == self.treatment and self.vetoed_by:
            raise ValueError("a vetoed treatment cannot win")
        return self

    @property
    def primary(self) -> MetricVerdict:
        """The verdict of the primary metric."""
        return next(metric for metric in self.metrics if metric.primary)

    @property
    def guardrails(self) -> tuple[MetricVerdict, ...]:
        """The verdicts of every metric except the primary."""
        return tuple(metric for metric in self.metrics if not metric.primary)
