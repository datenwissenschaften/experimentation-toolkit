"""Plain-language wording of estimates, changes and evidence."""

from experimentation_toolkit.decision.models import ExperimentVerdict, MetricVerdict
from experimentation_toolkit.models.enums import CorrectionMethod, MetricType
from experimentation_toolkit.models.results import AnalysisResult

CORRECTIONS = {
    CorrectionMethod.BONFERRONI: "Bonferroni",
    CorrectionMethod.HOLM: "Holm",
    CorrectionMethod.BENJAMINI_HOCHBERG: "Benjamini-Hochberg",
}


def _is_rate(result: AnalysisResult) -> bool:
    return result.metric_type is MetricType.PROPORTION


def level(result: AnalysisResult, value: float) -> str:
    """A rate as a percentage, anything else with three significant digits."""
    return f"{value:.1%}" if _is_rate(result) else f"{value:.3g}"


def _signed(result: AnalysisResult, value: float) -> str:
    return f"{value * 100:+.1f}" if _is_rate(result) else f"{value:+.3g}"


def _unit(result: AnalysisResult) -> str:
    return " percentage points" if _is_rate(result) else ""


def _plural(count: int, noun: str) -> str:
    """A count with its noun, plural unless one."""
    return f"{count} {noun}" if count == 1 else f"{count} {noun}s"


def change(result: AnalysisResult) -> str:
    """The absolute change, with the relative change when it is defined."""
    absolute = f"{_signed(result, result.absolute_effect)}{_unit(result)}"
    if result.relative_effect is None:
        return absolute
    return f"{absolute}, {result.relative_effect:+.1%} relative"


def movement(metric: MetricVerdict, result: AnalysisResult) -> str:
    """How the treatment moved a metric, from control to treatment."""
    verb = "left unchanged"
    if result.absolute_effect > 0:
        verb = "raised"
    if result.absolute_effect < 0:
        verb = "lowered"
    control = level(result, result.control_estimate)
    treatment = level(result, result.treatment_estimate)
    return f"{verb} {metric.metric} from {control} to {treatment} ({change(result)})"


def evidence(verdict: ExperimentVerdict, metric: MetricVerdict, result: AnalysisResult) -> str:
    """The interval and the corrected p-value, against the threshold."""
    interval = result.confidence_interval
    if interval.lower is None or interval.upper is None or metric.adjusted_p_value is None:
        return f"The test of {metric.metric} is undefined, so there is no evidence either way."
    tested = sum(item.adjusted_p_value is not None for item in verdict.metrics)
    side = "below" if metric.adjusted_p_value <= verdict.alpha else "above"
    return (
        f"The {interval.confidence_level:.0%} confidence interval for the change is "
        f"{_signed(result, interval.lower)} to {_signed(result, interval.upper)}{_unit(result)}. "
        f"After {CORRECTIONS[verdict.correction]} correction across {_plural(tested, 'metric')} "
        f"the p-value is {metric.adjusted_p_value:.2g}, {side} the {verdict.alpha:g} threshold."
    )
