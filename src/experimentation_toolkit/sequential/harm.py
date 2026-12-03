"""Sequential before/after monitoring for harm after a deploy."""

import numpy.typing as npt
from pydantic import Field

from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.models.enums import AlternativeHypothesis, Direction, SpendingFunction
from experimentation_toolkit.models.results import SequentialTestResult
from experimentation_toolkit.sequential.continuous import analyze_sequential_continuous
from experimentation_toolkit.validation.inputs import normalize_numeric_sample

_FIRST_LOOK = 2


class HarmResult(ToolkitModel):
    """Whether a change made a metric worse, and how soon that showed."""

    harmed: bool
    detected_after: int | None = Field(
        ge=_FIRST_LOOK, description="Observations after the change at the first crossing"
    )
    monitoring: SequentialTestResult


def detect_harm(
    *,
    before: npt.ArrayLike,
    after: npt.ArrayLike,
    maximum_after: int,
    better: Direction,
    alpha: float,
    spending: SpendingFunction | str,
    metric_name: str | None,
) -> HarmResult:
    """Look for harm after every new observation since a change, such as a deploy.

    The observations before the change are the fixed control. Each observation after
    it adds one look, from the second on, up to ``maximum_after``, fixed before
    monitoring starts. The one-sided test points in the harmful direction, so a crossing
    means the change made the metric worse; no crossing is not evidence of no harm.
    """
    # A plain "higher" would never be `Direction.HIGHER` by identity and silently flip the test.
    direction = Direction(better)
    control, _ = normalize_numeric_sample(before, "before", nonfinite_policy="raise")
    treatment, _ = normalize_numeric_sample(after, "after", nonfinite_policy="raise")
    looks = list(range(_FIRST_LOOK, treatment.size + 1))
    monitoring = analyze_sequential_continuous(
        control=control,
        treatment=treatment,
        control_looks=[control.size] * len(looks),
        treatment_looks=looks,
        maximum_control_size=control.size,
        maximum_treatment_size=maximum_after,
        alpha=alpha,
        alternative=(
            AlternativeHypothesis.LESS
            if direction is Direction.HIGHER
            else AlternativeHypothesis.GREATER
        ),
        spending=spending,
        metric_name=metric_name,
    )
    crossed = monitoring.crossed_at_look
    return HarmResult(
        harmed=monitoring.crossed,
        detected_after=None if crossed is None else looks[crossed],
        monitoring=monitoring,
    )
