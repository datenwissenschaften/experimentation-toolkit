"""Per-arm sample sizes and the weeks of traffic they take."""

from math import ceil, inf

from scipy import stats

from experimentation_toolkit.models.enums import AlternativeHypothesis, MDEType, MetricType
from experimentation_toolkit.planning.models import (
    Baseline,
    CandidateMetric,
    ExperimentCandidate,
    MetricSizing,
    PlanAssumptions,
)
from experimentation_toolkit.power import proportion_sample_size

_ARMS = 2


def _rate_needed(baseline: Baseline, alpha: float, assumptions: PlanAssumptions) -> int | None:
    if not 0.0 < baseline.mean < baseline.mean * (1.0 + assumptions.minimum_effect) < 1.0:
        return None
    return proportion_sample_size(
        baseline_rate=baseline.mean,
        minimum_detectable_effect=assumptions.minimum_effect,
        mde_type=MDEType.RELATIVE,
        alpha=alpha,
        power=assumptions.power,
        allocation_ratio=1.0,
        alternative=AlternativeHypothesis.TWO_SIDED,
    ).control_sample_size


def _mean_needed(baseline: Baseline, alpha: float, assumptions: PlanAssumptions) -> int | None:
    effect = assumptions.minimum_effect * abs(baseline.mean)
    if effect == 0.0:
        return None
    quantiles = float(stats.norm.ppf(1.0 - alpha / 2.0) + stats.norm.ppf(assumptions.power))
    return ceil(_ARMS * (quantiles * baseline.standard_deviation / effect) ** 2)


def needed_per_arm(
    metric: CandidateMetric, minimum: int, alpha: float, assumptions: PlanAssumptions
) -> int | None:
    """Exposures per arm to detect the minimum relative effect, at least ``minimum``."""
    if metric.baseline is None:
        return None
    sized = _rate_needed if metric.metric_type is MetricType.PROPORTION else _mean_needed
    found = sized(metric.baseline, alpha, assumptions)
    return None if found is None else max(found, minimum)


def weeks_of_data(needed: int | None, per_arm_week: float) -> float:
    """Weeks of traffic that ``needed`` exposures per arm take; infinite when never."""
    return inf if needed is None or per_arm_week == 0.0 else needed / per_arm_week


def sizings(
    candidate: ExperimentCandidate, assumptions: PlanAssumptions
) -> tuple[MetricSizing, ...]:
    """Size every metric of an experiment at the full alpha."""
    found = []
    for metric in candidate.metrics:
        needed = needed_per_arm(metric, candidate.minimum_per_arm, assumptions.alpha, assumptions)
        weeks = weeks_of_data(needed, candidate.exposures_per_arm_per_week)
        found.append(
            MetricSizing(
                metric=metric.name,
                needed_per_arm=needed,
                weeks_of_data=None if weeks == inf else weeks,
            )
        )
    return tuple(found)
