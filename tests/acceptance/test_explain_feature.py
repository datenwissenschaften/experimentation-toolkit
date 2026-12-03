from datetime import UTC, datetime
from typing import Any

from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import (
    Direction,
    ExperimentStatus,
    MetricEvidence,
    PlannedExperiment,
    PrimaryMetric,
    SRMResult,
    analyze_proportion,
    check_sample_ratio_mismatch,
    explain_verdict,
    judge_experiment,
)

scenarios("explain.feature")

PLAYS = 5000


def _srm(counts: dict[str, int]) -> SRMResult:
    return check_sample_ratio_mismatch(
        observed_counts=counts,
        expected_proportions={arm: 0.5 for arm in counts},
        significance_level=0.01,
    )


def _rate(
    name: str, better: Direction, primary: bool, hits: tuple[int, int], totals: tuple[int, int]
) -> MetricEvidence:
    result = analyze_proportion(
        control_successes=hits[0],
        control_total=totals[0],
        treatment_successes=hits[1],
        treatment_total=totals[1],
        confidence_level=0.95,
        alternative="two-sided",
        metric_name=name,
    )
    return MetricEvidence(name=name, better=better, primary=primary, result=result)


@given(
    parsers.parse(
        'the music round "{experiment}" where "{treatment}" raised kept_rate from {control_hits:d} '
        'to {treatment_hits:d} of {plays:d} plays against "{control}"'
    )
)
def music_round(
    context: dict[str, Any],
    experiment: str,
    treatment: str,
    control_hits: int,
    treatment_hits: int,
    plays: int,
    control: str,
) -> None:
    context.update(
        experiment=experiment,
        control=control,
        treatment=treatment,
        srm=_srm({control: plays, treatment: plays}),
        metrics=[
            _rate(
                "kept_rate", Direction.HIGHER, True, (control_hits, treatment_hits), (plays, plays)
            )
        ],
        plan=None,
    )


@given(
    parsers.parse(
        "the guardrail muted_rate rose from {control_hits:d} to {treatment_hits:d} "
        "of {plays:d} plays"
    )
)
def muted_guardrail(
    context: dict[str, Any], control_hits: int, treatment_hits: int, plays: int
) -> None:
    context["metrics"].append(
        _rate("muted_rate", Direction.LOWER, False, (control_hits, treatment_hits), (plays, plays))
    )


@given(
    parsers.parse(
        'the Shorts hook test "{experiment}" where "{treatment}" has not reached its minimum '
        'sample against "{control}"'
    )
)
def shorts_hook(context: dict[str, Any], experiment: str, treatment: str, control: str) -> None:
    context.update(
        experiment=experiment,
        control=control,
        treatment=treatment,
        srm=_srm({control: 3, treatment: 3}),
        metrics=[
            MetricEvidence(
                name="views_after_48h", better=Direction.HIGHER, primary=True, result=None
            )
        ],
    )


@given(parsers.parse("the plan expects {weeks:d} more weeks to reach {needed:d} Shorts per arm"))
def shorts_plan(context: dict[str, Any], weeks: int, needed: int) -> None:
    context["plan"] = PlannedExperiment(
        name=context["experiment"],
        surface="shorts",
        status=ExperimentStatus.RUNNING,
        primary=PrimaryMetric(metric="views_after_48h", since=datetime(2026, 11, 1, tzinfo=UTC)),
        sizings=(),
        alpha=0.05,
        exposures_per_week=2.0,
        gathered_per_arm=6,
        needed_per_arm=needed,
        weeks_to_decision=float(weeks),
    )


@given(
    parsers.parse(
        'the arcade test "{experiment}" where "{treatment}" got {treatment_visits:d} visits '
        'against {control_visits:d} for "{control}"'
    )
)
def arcade_mismatch(
    context: dict[str, Any],
    experiment: str,
    treatment: str,
    treatment_visits: int,
    control_visits: int,
    control: str,
) -> None:
    totals = (control_visits, treatment_visits)
    context.update(
        experiment=experiment,
        control=control,
        treatment=treatment,
        srm=_srm({control: control_visits, treatment: treatment_visits}),
        metrics=[_rate("play_rate", Direction.HIGHER, True, (800, 900), totals)],
        plan=None,
    )


def _explained(context: dict[str, Any]) -> Any:
    verdict = judge_experiment(
        experiment=context["experiment"],
        control=context["control"],
        treatment=context["treatment"],
        metrics=context["metrics"],
        srm=context["srm"],
        correction="holm",
        alpha=0.05,
    )
    return explain_verdict(verdict, plan=context["plan"])


@when("the result is explained")
def explained(context: dict[str, Any]) -> None:
    context["explanation"] = _explained(context)


@when("the result is explained twice")
def explained_twice(context: dict[str, Any]) -> None:
    context["explanations"] = [_explained(context).to_markdown() for _ in range(2)]


@then(parsers.parse('the headline reads "{text}"'))
def headline(context: dict[str, Any], text: str) -> None:
    assert context["explanation"].headline == text


@then(parsers.parse('what happened reads "{text}"'))
def outcome(context: dict[str, Any], text: str) -> None:
    assert context["explanation"].outcome == text


@then(parsers.parse('how sure we are mentions "{text}"'))
def certainty(context: dict[str, Any], text: str) -> None:
    assert text in context["explanation"].certainty


@then(parsers.parse('what comes next reads "{text}"'))
def next_step(context: dict[str, Any], text: str) -> None:
    assert context["explanation"].next_step == text


@then(parsers.parse('what comes next mentions "{text}"'))
def next_step_mentions(context: dict[str, Any], text: str) -> None:
    assert text in context["explanation"].next_step


@then("both explanations are identical")
def identical(context: dict[str, Any]) -> None:
    first, second = context["explanations"]
    assert first == second
