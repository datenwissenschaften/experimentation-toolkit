from datetime import UTC, datetime

import pytest

from experimentation_toolkit import (
    AnalysisResult,
    Direction,
    ExperimentStatus,
    ExperimentVerdict,
    MetricEvidence,
    PlannedExperiment,
    PrimaryMetric,
    analyze_continuous,
    analyze_proportion,
    explain_verdict,
    judge_experiment,
)


def _verdict(result: AnalysisResult, correction: str = "holm") -> ExperimentVerdict:
    return judge_experiment(
        experiment="board_cta",
        control="current",
        treatment="beat",
        metrics=[
            MetricEvidence(name="play_rate", better=Direction.HIGHER, primary=True, result=result)
        ],
        srm=None,
        correction=correction,
        alpha=0.05,
    )


def _rate(treatment: int) -> AnalysisResult:
    return analyze_proportion(
        control_successes=800,
        control_total=4_000,
        treatment_successes=treatment,
        treatment_total=4_000,
        confidence_level=0.95,
        alternative="two-sided",
        metric_name="play_rate",
    )


def _plan(weeks: float | None) -> PlannedExperiment:
    return PlannedExperiment(
        name="board_cta",
        surface="site",
        status=ExperimentStatus.RUNNING,
        primary=PrimaryMetric(metric="play_rate", since=datetime(2026, 11, 1, tzinfo=UTC)),
        sizings=(),
        alpha=0.05,
        exposures_per_week=4_000.0,
        gathered_per_arm=4_000,
        needed_per_arm=6_500,
        weeks_to_decision=weeks,
    )


def test_a_worse_challenger_keeps_the_control() -> None:
    explanation = explain_verdict(_verdict(_rate(650)), plan=None)
    assert explanation.headline == "board_cta: current stays, beat did worse"
    assert explanation.next_step.startswith("Keep current, delete the beat code path")


def test_an_unreachable_decision_asks_for_a_bolder_challenger() -> None:
    explanation = explain_verdict(_verdict(_rate(810)), plan=_plan(None))
    assert explanation.headline == "board_cta: no clear winner yet"
    assert "bolder challenger" in explanation.next_step


def test_a_finished_sample_without_a_winner_keeps_the_control() -> None:
    explanation = explain_verdict(_verdict(_rate(810)), plan=_plan(0.0))
    assert explanation.next_step.startswith("It has its planned sample")


def test_continuous_metrics_read_as_plain_numbers() -> None:
    views = analyze_continuous(
        control=[120.0, 140.0, 135.0, 150.0, 128.0, 133.0],
        treatment=[210.0, 190.0, 205.0, 220.0, 198.0, 215.0],
        metric_name="views_after_48h",
    )
    explanation = explain_verdict(_verdict(views, correction="benjamini-hochberg"), plan=None)
    assert "from 134 to 206 (+72, +53.6% relative)" in explanation.outcome
    assert "Benjamini-Hochberg correction across 1 metric" in explanation.certainty


def test_an_undefined_test_says_so() -> None:
    flat = analyze_continuous(control=[3.0, 3.0, 3.0], treatment=[3.0, 3.0, 3.0])
    explanation = explain_verdict(_verdict(flat), plan=None)
    assert "undefined" in explanation.certainty


def test_the_markdown_brief_has_the_four_questions() -> None:
    brief = explain_verdict(_verdict(_rate(900)), plan=None).to_markdown()
    for question in ("What we tested", "What happened", "How sure we are", "What comes next"):
        assert question in brief


def test_a_plan_of_another_experiment_is_rejected() -> None:
    with pytest.raises(ValueError, match="plan must belong"):
        explain_verdict(
            _verdict(_rate(900)), plan=_plan(1.0).model_copy(update={"name": "play_button"})
        )
