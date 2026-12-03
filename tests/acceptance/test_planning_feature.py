from datetime import UTC, datetime
from math import sqrt
from typing import Any

import pytest
from pydantic import ValidationError
from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import (
    Baseline,
    CandidateMetric,
    ExperimentCandidate,
    ExperimentStatus,
    MetricType,
    PlanAssumptions,
    PrimaryMetric,
    plan_portfolio,
)

scenarios("planning.feature")

NOW = datetime(2026, 12, 3, 9, 0, tzinfo=UTC)
LAST_PLAN = datetime(2026, 11, 26, 9, 0, tzinfo=UTC)


@pytest.fixture
def context() -> dict[str, Any]:
    return {"candidates": {}}


@given(
    parsers.parse(
        "plans sized for alpha {alpha:f}, power {power:f} and a {effect:d} percent relative effect"
    )
)
def sized_for(context: dict[str, Any], alpha: float, power: float, effect: int) -> None:
    context.update(alpha=alpha, power=power, minimum_effect=effect / 100)


@given(
    parsers.parse(
        "experiments must decide within {horizon:d} weeks of an {window:d}-week data window"
    )
)
def horizon(context: dict[str, Any], horizon: int, window: int) -> None:
    context.update(horizon_weeks=horizon, window_weeks=window)


@given(parsers.parse("a primary metric only changes for a {speedup:f} times faster decision"))
def speedup(context: dict[str, Any], speedup: float) -> None:
    context["switch_speedup"] = speedup


@given(
    parsers.parse(
        'the site experiment "{name}" with {visits:d} visits per arm per week '
        "and a play rate of {rate:d} percent"
    )
)
def site_experiment(context: dict[str, Any], name: str, visits: int, rate: int) -> None:
    mean = rate / 100
    metric = CandidateMetric(
        name="play_rate",
        metric_type=MetricType.PROPORTION,
        baseline=Baseline(mean=mean, standard_deviation=sqrt(mean * (1 - mean))),
    )
    context["candidates"][name] = ExperimentCandidate(
        name=name,
        surface="site",
        exposures_per_arm_per_week=visits,
        gathered_per_arm=visits,
        minimum_per_arm=200,
        metrics=(metric,),
        primary=None,
        winner=None,
    )


@given(
    parsers.parse(
        'the stream experiment "{name}" with {blocks:d} blocks per arm per week and the metrics'
    )
)
def stream_experiment(
    context: dict[str, Any], name: str, blocks: int, datatable: list[list[str]]
) -> None:
    metrics = tuple(
        CandidateMetric(
            name=row[0],
            metric_type=MetricType.CONTINUOUS,
            baseline=Baseline(mean=float(row[1]), standard_deviation=float(row[2])),
        )
        for row in datatable[1:]
    )
    context["candidates"][name] = ExperimentCandidate(
        name=name,
        surface="stream",
        exposures_per_arm_per_week=blocks,
        gathered_per_arm=blocks,
        minimum_per_arm=24,
        metrics=metrics,
        primary=None,
        winner=None,
    )


def _update(context: dict[str, Any], name: str, **changes: object) -> None:
    candidate = context["candidates"][name]
    context["candidates"][name] = candidate.model_copy(update=changes)


@given(parsers.parse('"{name}" was decided for "{winner}"'))
def decided(context: dict[str, Any], name: str, winner: str) -> None:
    _update(context, name, winner=winner)


@given(parsers.parse('"{metric}" was the primary metric of "{name}"'))
def previous_primary(context: dict[str, Any], metric: str, name: str) -> None:
    _update(context, name, primary=PrimaryMetric(metric=metric, since=LAST_PLAN))


def _assumptions(context: dict[str, Any]) -> PlanAssumptions:
    fields = ("alpha", "power", "minimum_effect", "horizon_weeks", "window_weeks", "switch_speedup")
    return PlanAssumptions(**{field: context[field] for field in fields})


@when("the portfolio is planned")
def planned(context: dict[str, Any]) -> None:
    plan = plan_portfolio(
        list(context["candidates"].values()), assumptions=_assumptions(context), now=NOW
    )
    context["planned"] = {experiment.name: experiment for experiment in plan.experiments}


@when(parsers.parse("plans must decide within {horizon:d} weeks of an {window:d}-week data window"))
def too_long(context: dict[str, Any], horizon: int, window: int) -> None:
    context.update(horizon_weeks=horizon, window_weeks=window)
    with pytest.raises(ValidationError) as error:
        _assumptions(context)
    context["error"] = str(error.value)


@then(parsers.parse('"{name}" is running at alpha {alpha:f}'))
def is_running(context: dict[str, Any], name: str, alpha: float) -> None:
    experiment = context["planned"][name]
    assert experiment.status is ExperimentStatus.RUNNING
    assert experiment.alpha == pytest.approx(alpha, abs=1e-4)


@then(parsers.parse('"{name}" is queued at alpha {alpha:f}'))
def is_queued(context: dict[str, Any], name: str, alpha: float) -> None:
    experiment = context["planned"][name]
    assert experiment.status is ExperimentStatus.QUEUED
    assert experiment.alpha == pytest.approx(alpha, abs=1e-4)


@then(parsers.parse('"{name}" cannot decide within the window'))
def cannot_decide(context: dict[str, Any], name: str) -> None:
    assert context["planned"][name].weeks_to_decision is None


@then(parsers.parse('"{name}" is decided'))
def is_decided(context: dict[str, Any], name: str) -> None:
    assert context["planned"][name].status is ExperimentStatus.DECIDED


@then(parsers.parse('the primary metric of "{name}" is "{metric}"'))
def primary_is(context: dict[str, Any], name: str, metric: str) -> None:
    assert context["planned"][name].primary.metric == metric
