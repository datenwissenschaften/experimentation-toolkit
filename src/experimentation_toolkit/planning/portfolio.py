"""Portfolio planning: which experiments run concurrently, and at which alpha."""

from collections.abc import Callable, Sequence
from datetime import datetime

from experimentation_toolkit.models.enums import ExperimentStatus
from experimentation_toolkit.planning.models import (
    ExperimentCandidate,
    PlanAssumptions,
    PlannedExperiment,
    PortfolioPlan,
    PrimaryMetric,
)
from experimentation_toolkit.planning.primary import choose_primary_metric
from experimentation_toolkit.planning.sizing import needed_per_arm, sizings, weeks_of_data

_ARMS = 2

Weeks = Callable[[ExperimentCandidate, float], float]


def _running(
    group: list[ExperimentCandidate], weeks: Weeks, assumptions: PlanAssumptions
) -> list[ExperimentCandidate]:
    undecided = sorted(
        (candidate for candidate in group if candidate.winner is None),
        key=lambda candidate: -candidate.exposures_per_arm_per_week,
    )
    chosen: list[ExperimentCandidate] = []
    for candidate in undecided:
        trial = [*chosen, candidate]
        split = assumptions.alpha / len(trial)
        if all(weeks(item, split) <= assumptions.horizon_weeks for item in trial):
            chosen = trial
    if chosen or not undecided:
        return chosen
    return [min(undecided, key=lambda candidate: weeks(candidate, assumptions.alpha))]


def _weeks_to_decision(
    candidate: ExperimentCandidate, needed: int | None, assumptions: PlanAssumptions
) -> float | None:
    reachable = candidate.exposures_per_arm_per_week * assumptions.window_weeks
    if needed is None or needed > reachable:
        return None
    return max(needed - candidate.gathered_per_arm, 0) / candidate.exposures_per_arm_per_week


def plan_portfolio(
    candidates: Sequence[ExperimentCandidate], *, assumptions: PlanAssumptions, now: datetime
) -> PortfolioPlan:
    """Plan the experiments of every surface for the next period.

    Per surface, undecided experiments join the running set from the most trafficked
    down, as long as every running experiment still decides within the horizon with
    the surface's alpha split evenly (Bonferroni) among them. If none fits, the one
    that decides soonest runs alone. The others queue, sized at the alpha they would
    get by joining.
    """
    names = [candidate.name for candidate in candidates]
    if len(names) != len(set(names)):
        raise ValueError("experiment names must be unique within a portfolio")
    primaries = {
        candidate.name: choose_primary_metric(candidate, assumptions=assumptions, now=now)
        for candidate in candidates
    }

    def needed(candidate: ExperimentCandidate, alpha: float) -> int | None:
        metric = next(m for m in candidate.metrics if m.name == primaries[candidate.name].metric)
        return needed_per_arm(metric, candidate.minimum_per_arm, alpha, assumptions)

    def weeks(candidate: ExperimentCandidate, alpha: float) -> float:
        return weeks_of_data(needed(candidate, alpha), candidate.exposures_per_arm_per_week)

    planned: dict[str, PlannedExperiment] = {}
    for surface in dict.fromkeys(candidate.surface for candidate in candidates):
        group = [candidate for candidate in candidates if candidate.surface == surface]
        running = {candidate.name for candidate in _running(group, weeks, assumptions)}
        for candidate in group:
            sharing = len(running) if candidate.name in running else len(running) + 1
            alpha = assumptions.alpha / sharing
            planned[candidate.name] = _planned(
                candidate,
                primaries[candidate.name],
                running,
                alpha,
                needed(candidate, alpha),
                assumptions,
            )
    return PortfolioPlan(
        assumptions=assumptions,
        computed_at=now,
        experiments=tuple(planned[name] for name in names),
    )


def _planned(
    candidate: ExperimentCandidate,
    primary: PrimaryMetric,
    running: set[str],
    alpha: float,
    needed: int | None,
    assumptions: PlanAssumptions,
) -> PlannedExperiment:
    if candidate.name in running:
        status = ExperimentStatus.RUNNING
    else:
        status = ExperimentStatus.QUEUED if candidate.winner is None else ExperimentStatus.DECIDED
    return PlannedExperiment(
        name=candidate.name,
        surface=candidate.surface,
        status=status,
        primary=primary,
        sizings=sizings(candidate, assumptions),
        alpha=alpha,
        exposures_per_week=candidate.exposures_per_arm_per_week * _ARMS,
        gathered_per_arm=candidate.gathered_per_arm,
        needed_per_arm=needed,
        weeks_to_decision=_weeks_to_decision(candidate, needed, assumptions),
    )
