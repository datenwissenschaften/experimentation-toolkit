"""Statistically explicit tools for classical controlled A/B experiments."""

from experimentation_toolkit.analysis import analyze_continuous, analyze_proportion
from experimentation_toolkit.assignment import (
    SwitchbackBlock,
    hashed_variant,
    in_holdout,
    switchback_block,
    switchback_variant,
    unit_interval,
)
from experimentation_toolkit.decision import (
    ExperimentVerdict,
    MetricEvidence,
    MetricVerdict,
    judge_experiment,
)
from experimentation_toolkit.diagnostics import check_sample_ratio_mismatch
from experimentation_toolkit.models import (
    AchievedPowerResult,
    AlternativeHypothesis,
    AnalysisResult,
    ConfidenceInterval,
    CorrectionMethod,
    DiagnosticResult,
    DiagnosticStatus,
    Direction,
    Experiment,
    ExperimentReport,
    ExperimentStatus,
    MDEType,
    Metric,
    MetricType,
    MultipleTestingResult,
    ProportionSampleSizeResult,
    SequentialTestResult,
    SpendingFunction,
    SRMResult,
    Variant,
    Verdict,
)
from experimentation_toolkit.multiple_testing import adjust_p_values
from experimentation_toolkit.power import proportion_achieved_power, proportion_sample_size
from experimentation_toolkit.sequential import (
    alpha_spent,
    analyze_sequential_continuous,
    group_sequential_boundaries,
)

__all__ = [
    "AchievedPowerResult",
    "AlternativeHypothesis",
    "AnalysisResult",
    "ConfidenceInterval",
    "CorrectionMethod",
    "DiagnosticResult",
    "DiagnosticStatus",
    "Direction",
    "Experiment",
    "ExperimentReport",
    "ExperimentStatus",
    "ExperimentVerdict",
    "MDEType",
    "Metric",
    "MetricEvidence",
    "MetricType",
    "MetricVerdict",
    "MultipleTestingResult",
    "ProportionSampleSizeResult",
    "SRMResult",
    "SequentialTestResult",
    "SpendingFunction",
    "SwitchbackBlock",
    "Variant",
    "Verdict",
    "adjust_p_values",
    "alpha_spent",
    "analyze_continuous",
    "analyze_proportion",
    "analyze_sequential_continuous",
    "check_sample_ratio_mismatch",
    "group_sequential_boundaries",
    "hashed_variant",
    "in_holdout",
    "judge_experiment",
    "proportion_achieved_power",
    "proportion_sample_size",
    "switchback_block",
    "switchback_variant",
    "unit_interval",
]

__version__ = "0.2.0"
