from typing import Any

import numpy as np
import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import ArmEvidence, apportion, in_holdout, thompson_allocation

scenarios("bandit.feature")

PRIOR_WORKER_SECONDS = 3600.0
DRAWS = 4000


@given("the Pip Express search measured its worker kinds")
def measured(context: dict[str, Any], datatable: list[list[str]]) -> None:
    context["evidence"] = [
        ArmEvidence(arm=row[0], reward=float(row[1]), events=int(row[2]), exposure=float(row[3]))
        for row in datatable[1:]
    ]


@when(parsers.parse("the search allocates with a floor of {percent:d} percent"))
def allocates(context: dict[str, Any], percent: int) -> None:
    context["floor"] = percent / 100
    try:
        allocations = thompson_allocation(
            context["evidence"],
            minimum_share=context["floor"],
            prior_exposure=PRIOR_WORKER_SECONDS,
            draws=DRAWS,
            rng=np.random.default_rng(20261203),
        )
    except ValueError as error:
        context["error"] = str(error)
        return
    context["shares"] = {allocation.arm: allocation.share for allocation in allocations}


@when(parsers.parse("{total:d} workers are apportioned by the shares"))
def apportioned(context: dict[str, Any], total: int) -> None:
    context["workers"] = apportion(context["shares"], total=total)


@when(parsers.parse("{turns:d} search turns of Pip Express draw a holdout of {percent:d} percent"))
def turns_draw(context: dict[str, Any], turns: int, percent: int) -> None:
    held = [
        turn
        for turn in range(turns)
        if in_holdout(surface="comet_courier", unit=str(turn), share=percent / 100)
    ]
    context["held_share"] = len(held) / turns


@then(parsers.parse('"{kind}" gets the largest share'))
def largest_share(context: dict[str, Any], kind: str) -> None:
    assert max(context["shares"], key=context["shares"].get) == kind


@then(parsers.parse("every kind gets at least {percent:d} percent"))
def floor_kept(context: dict[str, Any], percent: int) -> None:
    assert min(context["shares"].values()) >= percent / 100


@then("the shares add up to 1")
def shares_sum(context: dict[str, Any]) -> None:
    assert sum(context["shares"].values()) == pytest.approx(1.0)


@then(parsers.parse("the worker counts add up to {total:d}"))
def workers_sum(context: dict[str, Any], total: int) -> None:
    assert sum(context["workers"].values()) == total


@then(parsers.parse("every kind gets at least {count:d} worker"))
def one_each(context: dict[str, Any], count: int) -> None:
    assert min(context["workers"].values()) >= count


@then(parsers.parse('"{kind}" gets the most workers'))
def most_workers(context: dict[str, Any], kind: str) -> None:
    assert max(context["workers"], key=context["workers"].get) == kind


@then(parsers.parse("between {low:d} and {high:d} percent of the turns are held out"))
def held_out(context: dict[str, Any], low: int, high: int) -> None:
    assert low / 100 < context["held_share"] < high / 100
