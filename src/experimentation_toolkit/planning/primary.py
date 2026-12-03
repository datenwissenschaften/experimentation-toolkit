"""Choice of the primary metric, with hysteresis."""

from datetime import datetime
from math import inf

from experimentation_toolkit.planning.models import (
    ExperimentCandidate,
    MetricSizing,
    PlanAssumptions,
    PrimaryMetric,
)
from experimentation_toolkit.planning.sizing import sizings


def _weeks(sizing: MetricSizing) -> float:
    return inf if sizing.weeks_of_data is None else sizing.weeks_of_data


def choose_primary_metric(
    candidate: ExperimentCandidate, *, assumptions: PlanAssumptions, now: datetime
) -> PrimaryMetric:
    """Pick the metric that decides soonest, and keep it until another is much faster.

    The current primary stays unless the fastest metric needs fewer than
    ``1 / switch_speedup`` of its weeks, so the primary does not flip with noise.
    """
    sized = {sizing.metric: sizing for sizing in sizings(candidate, assumptions)}
    fastest = min(sized.values(), key=_weeks)
    previous = candidate.primary
    if previous is None or previous.metric not in sized:
        return PrimaryMetric(metric=fastest.metric, since=now)
    if _weeks(fastest) * assumptions.switch_speedup < _weeks(sized[previous.metric]):
        return PrimaryMetric(metric=fastest.metric, since=now)
    return previous
