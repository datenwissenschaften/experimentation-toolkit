"""SRM-gated, multiplicity-corrected verdicts with a guardrail veto."""

from collections.abc import Sequence

from experimentation_toolkit.decision.models import ExperimentVerdict, MetricEvidence, MetricVerdict
from experimentation_toolkit.models.enums import (
    CorrectionMethod,
    DiagnosticStatus,
    Direction,
    Verdict,
)
from experimentation_toolkit.models.results import AnalysisResult, SRMResult
from experimentation_toolkit.multiple_testing import adjust_p_values
from experimentation_toolkit.validation.inputs import validate_probability


def _validate(
    control: str, treatment: str, metrics: Sequence[MetricEvidence], srm: SRMResult | None
) -> None:
    if control == treatment:
        raise ValueError("control and treatment must have different names")
    names = [metric.name for metric in metrics]
    if len(names) != len(set(names)):
        raise ValueError("metric names must be unique within an experiment")
    if sum(metric.primary for metric in metrics) != 1:
        raise ValueError("an experiment needs exactly one primary metric")
    if srm is not None and set(srm.observed_counts) != {control, treatment}:
        raise ValueError("the SRM check must count exactly the control and treatment arms")


def _with_north_star(
    metrics: Sequence[MetricEvidence], north_star: str | None
) -> Sequence[MetricEvidence]:
    if north_star is None:
        return metrics
    if north_star not in {metric.name for metric in metrics}:
        raise ValueError(f"the north star {north_star} must be one of the metrics")
    if any(metric.primary for metric in metrics):
        return metrics
    return [
        metric.model_copy(update={"primary": True}) if metric.name == north_star else metric
        for metric in metrics
    ]


def _adjusted(
    metrics: Sequence[MetricEvidence], correction: CorrectionMethod, alpha: float
) -> dict[str, float]:
    tested = {
        metric.name: metric.result.p_value
        for metric in metrics
        if metric.result is not None and metric.result.p_value is not None
    }
    if not tested:
        return {}
    corrected = adjust_p_values(
        tested.values(), method=correction, alpha=alpha, hypothesis_labels=list(tested)
    )
    return dict(zip(tested, corrected.adjusted_p_values, strict=True))


def _direction(better: Direction, result: AnalysisResult, adjusted: float, alpha: float) -> Verdict:
    lower, upper = result.confidence_interval.lower, result.confidence_interval.upper
    if adjusted > alpha or lower is None or upper is None:
        return Verdict.UNCLEAR
    if lower > 0.0:
        return Verdict.BETTER if better is Direction.HIGHER else Verdict.WORSE
    if upper < 0.0:
        return Verdict.WORSE if better is Direction.HIGHER else Verdict.BETTER
    return Verdict.UNCLEAR


def _metric_verdict(
    metric: MetricEvidence, adjusted: dict[str, float], srm_failed: bool, alpha: float
) -> MetricVerdict:
    p_value = adjusted.get(metric.name)
    if metric.result is None:
        verdict = Verdict.TOO_FEW
    elif p_value is None:
        verdict = Verdict.UNCLEAR
    elif srm_failed:
        verdict = Verdict.MISMATCH
    else:
        verdict = _direction(metric.better, metric.result, p_value, alpha)
    return MetricVerdict(
        metric=metric.name,
        better=metric.better,
        primary=metric.primary,
        verdict=verdict,
        adjusted_p_value=p_value,
        result=metric.result,
    )


def judge_experiment(
    *,
    experiment: str,
    control: str,
    treatment: str,
    metrics: Sequence[MetricEvidence],
    srm: SRMResult | None,
    correction: CorrectionMethod | str,
    alpha: float,
    north_star: str | None = None,
) -> ExperimentVerdict:
    """Decide a two-arm experiment from its primary metric and guardrails.

    The p-values of all analysed metrics form one family, corrected with ``correction``.
    A metric is better or worse only when its adjusted p-value is at most ``alpha`` and
    its confidence interval excludes zero. A failed SRM check turns every analysed metric
    into a mismatch, because the arms are no longer comparable. The primary metric names
    the winner, and a guardrail that got worse vetoes a treatment win. Pass ``srm=None``
    only for arms that were not randomized, such as before and after a deploy.

    ``north_star`` names the product's goal metric, which must be one of the metrics. It
    is the primary metric unless another metric is marked primary; then it is a guardrail,
    so a win that hurts it is vetoed.
    """
    metrics = _with_north_star(metrics, north_star)
    _validate(control, treatment, metrics, srm)
    correction = CorrectionMethod(correction)
    alpha = validate_probability(alpha, "alpha", open_interval=True)
    adjusted = _adjusted(metrics, correction, alpha)
    srm_failed = srm is not None and srm.status is DiagnosticStatus.FAIL
    verdicts = tuple(_metric_verdict(metric, adjusted, srm_failed, alpha) for metric in metrics)
    primary = next(verdict for verdict in verdicts if verdict.primary)
    winner = {Verdict.BETTER: treatment, Verdict.WORSE: control}.get(primary.verdict)
    vetoed_by = tuple(
        verdict.metric
        for verdict in verdicts
        if not verdict.primary and verdict.verdict is Verdict.WORSE
    )
    return ExperimentVerdict(
        experiment=experiment,
        control=control,
        treatment=treatment,
        alpha=alpha,
        correction=correction,
        srm=srm,
        metrics=verdicts,
        winner=None if vetoed_by and winner == treatment else winner,
        vetoed_by=vetoed_by,
    )
