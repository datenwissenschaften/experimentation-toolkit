from typing import Any

import numpy as np
from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import Direction, detect_harm

scenarios("harm.feature")

HOURLY_SPREAD = 20.0


def _hours(mean: float, hours: int, seed: int) -> list[float]:
    return list(np.random.default_rng(seed).normal(mean, HOURLY_SPREAD, hours))


@given(
    parsers.parse(
        "the Pip Express search saved about {mean:d} frames per hour in the {hours:d} hours "
        "before a deploy"
    )
)
def before(context: dict[str, Any], mean: int, hours: int) -> None:
    context["before"] = _hours(mean, hours, seed=2026)


@given(
    parsers.parse("it saves about {mean:d} frames per hour in the {hours:d} hours after the deploy")
)
def after(context: dict[str, Any], mean: int, hours: int) -> None:
    context["after"] = _hours(mean, hours, seed=1203)


@when(
    parsers.parse(
        "the deploy is monitored for harm over at most {maximum:d} hours at alpha {alpha:f}"
    )
)
def monitored(context: dict[str, Any], maximum: int, alpha: float) -> None:
    try:
        context["harm"] = detect_harm(
            before=context["before"],
            after=context["after"],
            maximum_after=maximum,
            better=Direction.HIGHER,
            alpha=alpha,
            spending="obrien-fleming",
            metric_name="frames_saved_per_hour",
        )
    except ValueError as error:
        context["error"] = str(error)


@then(parsers.parse("harm is detected within {hours:d} hours"))
def harm_detected(context: dict[str, Any], hours: int) -> None:
    assert context["harm"].harmed
    assert context["harm"].detected_after <= hours


@then("no harm is detected")
def no_harm(context: dict[str, Any]) -> None:
    assert not context["harm"].harmed
    assert context["harm"].detected_after is None
