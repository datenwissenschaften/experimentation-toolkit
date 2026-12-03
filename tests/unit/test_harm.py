import numpy as np
import pytest

from experimentation_toolkit import Direction, HarmResult, detect_harm

BEFORE = list(np.random.default_rng(2026).normal(150.0, 20.0, 72))


def _harm(after: list[float], better: Direction) -> HarmResult:
    return detect_harm(
        before=BEFORE,
        after=after,
        maximum_after=72,
        better=better,
        alpha=0.05,
        spending="obrien-fleming",
        metric_name="seconds_per_level",
    )


def test_a_rise_is_harm_when_lower_is_better() -> None:
    slower = list(np.random.default_rng(1203).normal(210.0, 20.0, 24))
    harm = _harm(slower, Direction.LOWER)
    assert harm.harmed
    assert harm.monitoring.alternative == "greater"


def test_a_rise_is_no_harm_when_higher_is_better() -> None:
    more = list(np.random.default_rng(1203).normal(210.0, 20.0, 24))
    assert not _harm(more, Direction.HIGHER).harmed


def test_every_hour_after_the_second_is_a_look() -> None:
    steady = list(np.random.default_rng(1203).normal(150.0, 20.0, 10))
    harm = _harm(steady, Direction.HIGHER)
    assert len(harm.monitoring.z_statistics) == 9


def test_more_hours_than_planned_are_rejected() -> None:
    long = list(np.random.default_rng(1203).normal(150.0, 20.0, 80))
    with pytest.raises(ValueError, match="maximum size"):
        _harm(long, Direction.HIGHER)


def test_a_plain_string_direction_points_the_test_the_same_way() -> None:
    lower = list(np.random.default_rng(2027).normal(100.0, 20.0, 24))
    harm = _harm(lower, "higher")  # type: ignore[arg-type]
    assert harm.harmed
    assert harm.monitoring.alternative == "less"


def test_an_unknown_direction_is_refused() -> None:
    with pytest.raises(ValueError, match="sideways"):
        _harm([150.0, 151.0], "sideways")  # type: ignore[arg-type]
