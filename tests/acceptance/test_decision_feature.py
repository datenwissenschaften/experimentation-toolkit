from typing import Any

from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit import (
    Direction,
    MetricEvidence,
    Verdict,
    analyze_proportion,
    check_sample_ratio_mismatch,
    judge_experiment,
)

scenarios("decision.feature")


@given(
    parsers.parse(
        'the music round "{experiment}" of Pip Express with the takes "{control}" and "{treatment}"'
    )
)
def music_round(context: dict[str, Any], experiment: str, control: str, treatment: str) -> None:
    context.update(experiment=experiment, control=control, treatment=treatment, metrics=[])


@given(parsers.parse("{visits:d} visits heard each take"))
def visits_each(context: dict[str, Any], visits: int) -> None:
    context["counts"] = {context["control"]: visits, context["treatment"]: visits}


@given(
    parsers.parse(
        'the assignment counted {control:d} visits for "{first}" but {treatment:d} for "{second}"'
    )
)
def assignment_counted(
    context: dict[str, Any], control: int, first: str, treatment: int, second: str
) -> None:
    context["counts"] = {first: control, second: treatment}


def _evidence(
    context: dict[str, Any], name: str, better: Direction, primary: bool, hits: tuple[int, int]
) -> MetricEvidence:
    counts = context["counts"]
    result = analyze_proportion(
        control_successes=hits[0],
        control_total=counts[context["control"]],
        treatment_successes=hits[1],
        treatment_total=counts[context["treatment"]],
        confidence_level=0.95,
        alternative="two-sided",
        metric_name=name,
    )
    return MetricEvidence(name=name, better=better, primary=primary, result=result)


@given(
    parsers.parse(
        '"{name}" is the primary metric with {control:d} {event} for "{first}" '
        'and {treatment:d} for "{second}"'
    )
)
def primary_metric(
    context: dict[str, Any],
    name: str,
    control: int,
    event: str,
    first: str,
    treatment: int,
    second: str,
) -> None:
    context["metrics"].append(
        _evidence(context, name, Direction.HIGHER, True, (control, treatment))
    )


@given(
    parsers.parse(
        '"{name}" is a guardrail where {better} is better with {control:d} {event} plays '
        'for "{first}" and {treatment:d} for "{second}"'
    )
)
def guardrail(
    context: dict[str, Any],
    name: str,
    better: str,
    control: int,
    event: str,
    first: str,
    treatment: int,
    second: str,
) -> None:
    context["metrics"].append(
        _evidence(context, name, Direction(better), False, (control, treatment))
    )


@given(parsers.parse('"{name}" is the primary metric that has not reached its minimum sample'))
def primary_too_few(context: dict[str, Any], name: str) -> None:
    context["metrics"].append(
        MetricEvidence(name=name, better=Direction.HIGHER, primary=True, result=None)
    )


@when(parsers.parse("the round is judged with Holm correction at alpha {alpha:f}"))
def judged(context: dict[str, Any], alpha: float) -> None:
    _judge(context, alpha, None)


@when(
    parsers.parse(
        "the round is judged with Holm correction at alpha {alpha:f} "
        'and the north star "{north_star}"'
    )
)
def judged_on_north_star(context: dict[str, Any], alpha: float, north_star: str) -> None:
    _judge(context, alpha, north_star)


def _judge(context: dict[str, Any], alpha: float, north_star: str | None) -> None:
    srm = check_sample_ratio_mismatch(
        observed_counts=context["counts"],
        expected_proportions={context["control"]: 0.5, context["treatment"]: 0.5},
        significance_level=0.01,
    )
    try:
        context["verdict"] = judge_experiment(
            experiment=context["experiment"],
            control=context["control"],
            treatment=context["treatment"],
            metrics=context["metrics"],
            srm=srm,
            correction="holm",
            alpha=alpha,
            north_star=north_star,
        )
    except ValueError as error:
        context["error"] = str(error)


@then(parsers.parse('the verdict for "{metric}" is "{verdict}"'))
def verdict_is(context: dict[str, Any], metric: str, verdict: str) -> None:
    found = next(item for item in context["verdict"].metrics if item.metric == metric)
    assert found.verdict is Verdict(verdict)


@then(parsers.parse('the winner is "{winner}"'))
def winner_is(context: dict[str, Any], winner: str) -> None:
    assert context["verdict"].winner == winner


@then("there is no winner")
def no_winner(context: dict[str, Any]) -> None:
    assert context["verdict"].winner is None


@then(parsers.parse('the win is vetoed by "{guardrail}"'))
def vetoed(context: dict[str, Any], guardrail: str) -> None:
    assert context["verdict"].vetoed_by == (guardrail,)


@then(parsers.parse('the unadjusted p-value of "{metric}" is below {alpha:f}'))
def unadjusted_below(context: dict[str, Any], metric: str, alpha: float) -> None:
    found = next(item for item in context["verdict"].metrics if item.metric == metric)
    assert found.result is not None
    assert found.result.p_value is not None and found.result.p_value < alpha
