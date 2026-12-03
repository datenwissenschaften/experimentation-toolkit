from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from experimentation_toolkit import (
    Baseline,
    CandidateMetric,
    ExperimentCandidate,
    MetricType,
    PlanAssumptions,
    PrimaryMetric,
    choose_primary_metric,
    plan_portfolio,
)

NOW = datetime(2026, 12, 3, tzinfo=UTC)
ASSUMPTIONS = PlanAssumptions(
    alpha=0.05,
    power=0.8,
    minimum_effect=0.1,
    horizon_weeks=4,
    window_weeks=8,
    switch_speedup=1.5,
)
CHAT = CandidateMetric(
    name="chat_messages_per_block",
    metric_type=MetricType.CONTINUOUS,
    baseline=Baseline(mean=12.0, standard_deviation=6.0),
)


def _title_style(**changes: object) -> ExperimentCandidate:
    candidate = ExperimentCandidate(
        name="title_style",
        surface="stream",
        exposures_per_arm_per_week=168.0,
        gathered_per_arm=100,
        minimum_per_arm=24,
        metrics=(CHAT,),
        primary=None,
        winner=None,
    )
    return candidate.model_copy(update=changes)


def test_a_continuous_metric_is_sized_by_the_normal_approximation() -> None:
    planned = plan_portfolio([_title_style()], assumptions=ASSUMPTIONS, now=NOW).experiments[0]
    assert planned.needed_per_arm == 393
    assert planned.sizings[0].weeks_of_data == pytest.approx(393 / 168)
    assert planned.weeks_to_decision == pytest.approx((393 - 100) / 168)
    assert planned.exposures_per_week == 336.0


def test_the_minimum_sample_is_a_floor() -> None:
    steady = CHAT.model_copy(update={"baseline": Baseline(mean=40.0, standard_deviation=1.0)})
    planned = plan_portfolio(
        [_title_style(metrics=(steady,))], assumptions=ASSUMPTIONS, now=NOW
    ).experiments[0]
    assert planned.needed_per_arm == 24


@pytest.mark.parametrize("mean", [0.0, 0.95])
def test_an_undetectable_rate_needs_no_sample(mean: float) -> None:
    rate = CandidateMetric(
        name="play_rate",
        metric_type=MetricType.PROPORTION,
        baseline=Baseline(mean=mean, standard_deviation=0.2),
    )
    planned = plan_portfolio(
        [_title_style(metrics=(rate,))], assumptions=ASSUMPTIONS, now=NOW
    ).experiments[0]
    assert planned.needed_per_arm is None
    assert planned.sizings[0].weeks_of_data is None
    assert planned.weeks_to_decision is None


def test_a_metric_without_data_is_not_sized() -> None:
    empty = CHAT.model_copy(update={"baseline": None})
    planned = plan_portfolio(
        [_title_style(metrics=(empty,))], assumptions=ASSUMPTIONS, now=NOW
    ).experiments[0]
    assert planned.needed_per_arm is None


def test_no_traffic_never_decides() -> None:
    planned = plan_portfolio(
        [_title_style(exposures_per_arm_per_week=0.0)], assumptions=ASSUMPTIONS, now=NOW
    ).experiments[0]
    assert planned.weeks_to_decision is None


def test_a_vanished_primary_is_replaced_by_the_fastest_metric() -> None:
    stale = PrimaryMetric(metric="average_viewers", since=datetime(2026, 11, 1, tzinfo=UTC))
    chosen = choose_primary_metric(_title_style(primary=stale), assumptions=ASSUMPTIONS, now=NOW)
    assert chosen == PrimaryMetric(metric="chat_messages_per_block", since=NOW)


def test_experiment_names_are_unique() -> None:
    with pytest.raises(ValueError, match="unique"):
        plan_portfolio([_title_style(), _title_style()], assumptions=ASSUMPTIONS, now=NOW)


def test_metric_names_are_unique() -> None:
    with pytest.raises(ValidationError, match="unique"):
        ExperimentCandidate.model_validate(
            _title_style().model_dump() | {"metrics": (CHAT.model_dump(), CHAT.model_dump())}
        )


def test_the_plan_needs_an_aware_time() -> None:
    with pytest.raises(ValidationError, match="timezone"):
        plan_portfolio([_title_style()], assumptions=ASSUMPTIONS, now=datetime(2026, 12, 3))


def test_a_much_faster_metric_takes_over_the_primary() -> None:
    viewers = CandidateMetric(
        name="average_viewers",
        metric_type=MetricType.CONTINUOUS,
        baseline=Baseline(mean=40.0, standard_deviation=4.0),
    )
    since = datetime(2026, 11, 1, tzinfo=UTC)
    chosen = choose_primary_metric(
        _title_style(
            metrics=(CHAT, viewers),
            primary=PrimaryMetric(metric="chat_messages_per_block", since=since),
        ),
        assumptions=ASSUMPTIONS,
        now=NOW,
    )
    assert chosen == PrimaryMetric(metric="average_viewers", since=NOW)
