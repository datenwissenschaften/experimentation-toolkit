from collections import Counter
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import (
    hashed_variant,
    in_holdout,
    switchback_block,
    switchback_variant,
)

scenarios("assignment.feature")

VISITS = 20_000


@given(parsers.parse('the music round "{experiment}" with the takes "{first}" and "{second}"'))
def music_round(context: dict[str, Any], experiment: str, first: str, second: str) -> None:
    context["experiment"] = experiment
    context["variants"] = (first, second)


@given(
    parsers.parse(
        'the stream experiment "{experiment}" with the styles "{first}" and "{second}" '
        "in {minutes:d}-minute blocks"
    )
)
def stream_experiment(
    context: dict[str, Any], experiment: str, first: str, second: str, minutes: int
) -> None:
    context["experiment"] = experiment
    context["variants"] = (first, second)
    context["minutes"] = minutes


@given(parsers.parse("an arcade holdout of {percent:d} percent"))
def arcade_holdout(context: dict[str, Any], percent: int) -> None:
    context["share"] = percent / 100


def _variant(context: dict[str, Any], visit: str) -> str:
    return hashed_variant(
        experiment=context["experiment"], variants=context["variants"], unit=visit
    )


@when(parsers.parse('the visit "{visit}" loads Pip Express three times'))
def visit_loads(context: dict[str, Any], visit: str) -> None:
    context["heard"] = {_variant(context, visit) for _ in range(3)}


@when(parsers.parse("{count:d} visits load Pip Express"))
def visits_load(context: dict[str, Any], count: int) -> None:
    context["counts"] = Counter(_variant(context, f"visit-{index}") for index in range(count))


@when("the stream runs for 24 hours")
def stream_runs(context: dict[str, Any]) -> None:
    start = datetime(2026, 12, 3, tzinfo=UTC)
    blocks = [
        switchback_block(start + timedelta(minutes=offset), minutes=context["minutes"])
        for offset in range(0, 24 * 60, context["minutes"])
    ]
    context["blocks"] = blocks
    context["shown"] = [
        switchback_variant(experiment=context["experiment"], variants=context["variants"], block=b)
        for b in blocks
    ]


@when(parsers.parse('the stream is live at "{moment}"'))
def stream_live(context: dict[str, Any], moment: str) -> None:
    context["block"] = switchback_block(datetime.fromisoformat(moment), minutes=context["minutes"])


@when(parsers.parse("{count:d} visits open the arcade"))
def visits_open_arcade(context: dict[str, Any], count: int) -> None:
    context["held"] = [
        visit
        for visit in (f"visit-{index}" for index in range(count))
        if in_holdout(surface="arcade", unit=visit, share=context["share"])
    ]
    context["visits"] = count


@when("the stream asks for the block of a moment without a time zone")
def naive_moment(context: dict[str, Any]) -> None:
    with pytest.raises(ValueError) as error:
        switchback_block(datetime(2026, 12, 3, 20, 15), minutes=context["minutes"])
    context["error"] = str(error.value)


@then(parsers.parse('it hears the take "{take}" every time'))
def hears_take(context: dict[str, Any], take: str) -> None:
    assert context["heard"] == {take}


@then(parsers.parse("each take is heard by between {low:d} and {high:d} percent of them"))
def even_split(context: dict[str, Any], low: int, high: int) -> None:
    for variant in context["variants"]:
        assert low / 100 < context["counts"][variant] / VISITS < high / 100


@then("every pair of consecutive blocks from the start of a cycle shows both styles")
def both_styles_per_cycle(context: dict[str, Any]) -> None:
    cycles: dict[int, list[str]] = {}
    for block, variant in zip(context["blocks"], context["shown"], strict=True):
        cycles.setdefault(block.index // len(context["variants"]), []).append(variant)
    complete = [shown for shown in cycles.values() if len(shown) == len(context["variants"])]
    assert len(complete) >= 23
    assert all(sorted(shown) == sorted(context["variants"]) for shown in complete)


@then(parsers.parse('the block runs from "{start}" to "{end}"'))
def block_bounds(context: dict[str, Any], start: str, end: str) -> None:
    assert context["block"].start == datetime.fromisoformat(start)
    assert context["block"].end == datetime.fromisoformat(end)


@then(parsers.parse("between {low:d} and {high:d} percent of them are held out"))
def holdout_share(context: dict[str, Any], low: int, high: int) -> None:
    assert low / 100 < len(context["held"]) / context["visits"] < high / 100


@then("a held-out visit stays held out")
def holdout_sticky(context: dict[str, Any]) -> None:
    visit = context["held"][0]
    assert in_holdout(surface="arcade", unit=visit, share=context["share"])
