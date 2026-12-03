import pytest

from experimentation_toolkit import (
    AnalysisResult,
    CorrectionMethod,
    Direction,
    ExperimentVerdict,
    MetricEvidence,
    SRMResult,
    Verdict,
    analyze_continuous,
    analyze_proportion,
    check_sample_ratio_mismatch,
    judge_experiment,
)

ARCADE = {"experiment": "play_button", "control": "current", "treatment": "race"}


def _rate(control: int, treatment: int, *, alternative: str = "two-sided") -> AnalysisResult:
    return analyze_proportion(
        control_successes=control,
        control_total=4_000,
        treatment_successes=treatment,
        treatment_total=4_000,
        confidence_level=0.95,
        alternative=alternative,
        metric_name="play_rate",
    )


def _srm(control: int, treatment: int) -> SRMResult:
    return check_sample_ratio_mismatch(
        observed_counts={"current": control, "race": treatment},
        expected_proportions={"current": 0.5, "race": 0.5},
        significance_level=0.01,
    )


def _judge(*metrics: MetricEvidence, correction: str = "holm") -> ExperimentVerdict:
    return judge_experiment(
        **ARCADE,
        metrics=metrics,
        srm=_srm(4_000, 4_000),
        correction=correction,
        alpha=0.05,
    )


def test_a_worse_primary_keeps_the_control() -> None:
    verdict = _judge(
        MetricEvidence(
            name="play_rate", better=Direction.HIGHER, primary=True, result=_rate(800, 650)
        )
    )
    assert verdict.primary.verdict is Verdict.WORSE
    assert verdict.winner == "current"


def test_lower_is_better_reads_a_drop_as_better() -> None:
    verdict = _judge(
        MetricEvidence(
            name="bounce_rate", better=Direction.LOWER, primary=True, result=_rate(1_400, 1_200)
        )
    )
    assert verdict.primary.verdict is Verdict.BETTER
    assert verdict.winner == "race"


def test_benjamini_hochberg_adjusts_the_family() -> None:
    verdict = _judge(
        MetricEvidence(
            name="play_rate", better=Direction.HIGHER, primary=True, result=_rate(800, 900)
        ),
        MetricEvidence(
            name="board_rate", better=Direction.HIGHER, primary=False, result=_rate(500, 510)
        ),
        correction=CorrectionMethod.BENJAMINI_HOCHBERG,
    )
    assert verdict.correction is CorrectionMethod.BENJAMINI_HOCHBERG
    assert verdict.primary.adjusted_p_value is not None
    assert verdict.primary.result is not None and verdict.primary.result.p_value is not None
    assert verdict.primary.adjusted_p_value == pytest.approx(2 * verdict.primary.result.p_value)


def test_unrandomized_arms_skip_the_srm_gate() -> None:
    before = [140.0, 150.0, 160.0, 155.0, 145.0, 150.0] * 4
    after = [180.0, 190.0, 200.0, 195.0, 185.0, 190.0] * 4
    verdict = judge_experiment(
        experiment="deploy 2.0.5",
        control="before",
        treatment="after",
        metrics=[
            MetricEvidence(
                name="frames_saved_per_hour",
                better=Direction.HIGHER,
                primary=True,
                result=analyze_continuous(control=before, treatment=after),
            )
        ],
        srm=None,
        correction="holm",
        alpha=0.05,
    )
    assert verdict.winner == "after"


def test_a_missing_p_value_is_unclear() -> None:
    flat = analyze_continuous(control=[3.0, 3.0, 3.0], treatment=[3.0, 3.0, 3.0])
    assert flat.p_value is None
    verdict = _judge(
        MetricEvidence(name="viewers", better=Direction.HIGHER, primary=True, result=flat)
    )
    assert verdict.primary.verdict is Verdict.UNCLEAR


def test_one_sided_analyses_are_rejected() -> None:
    with pytest.raises(ValueError, match="two-sided"):
        MetricEvidence(
            name="play_rate",
            better=Direction.HIGHER,
            primary=True,
            result=_rate(800, 900, alternative="greater"),
        )


def test_metric_names_must_be_unique() -> None:
    metric = MetricEvidence(name="play_rate", better=Direction.HIGHER, primary=True, result=None)
    with pytest.raises(ValueError, match="unique"):
        _judge(metric, metric.model_copy(update={"primary": False}))


def test_the_srm_check_must_count_the_experiment_arms() -> None:
    with pytest.raises(ValueError, match="SRM"):
        judge_experiment(
            experiment="board_cta",
            control="current",
            treatment="beat",
            metrics=[
                MetricEvidence(name="play_rate", better=Direction.HIGHER, primary=True, result=None)
            ],
            srm=_srm(4_000, 4_000),
            correction="holm",
            alpha=0.05,
        )


def test_a_vetoed_treatment_cannot_be_serialized_as_winner() -> None:
    verdict = _judge(
        MetricEvidence(
            name="play_rate", better=Direction.HIGHER, primary=True, result=_rate(800, 900)
        )
    )
    with pytest.raises(ValueError, match="vetoed"):
        ExperimentVerdict.model_validate(
            verdict.model_dump() | {"winner": "race", "vetoed_by": ("bounce_rate",)}
        )
