"""Enumerations shared by the public API."""

from enum import StrEnum


class AlternativeHypothesis(StrEnum):
    """Direction of the treatment-minus-control hypothesis test."""

    TWO_SIDED = "two-sided"
    GREATER = "greater"
    LESS = "less"


class MetricType(StrEnum):
    """Supported metric families."""

    PROPORTION = "proportion"
    CONTINUOUS = "continuous"


class DiagnosticStatus(StrEnum):
    """Status of a factual diagnostic check."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


class CorrectionMethod(StrEnum):
    """Supported multiple-testing procedures."""

    BONFERRONI = "bonferroni"
    HOLM = "holm"
    BENJAMINI_HOCHBERG = "benjamini-hochberg"


class MDEType(StrEnum):
    """Scale on which a minimum detectable effect is supplied."""

    ABSOLUTE = "absolute"
    RELATIVE = "relative"


class SpendingFunction(StrEnum):
    """Lan-DeMets alpha-spending functions for group-sequential monitoring."""

    O_BRIEN_FLEMING = "obrien-fleming"
    POCOCK = "pocock"


class Direction(StrEnum):
    """Which direction of a metric counts as an improvement."""

    HIGHER = "higher"
    LOWER = "lower"


class Verdict(StrEnum):
    """Decision for one metric of an experiment."""

    BETTER = "better"
    WORSE = "worse"
    UNCLEAR = "no clear change"
    TOO_FEW = "not enough data yet"
    MISMATCH = "sample ratio mismatch"


class ExperimentStatus(StrEnum):
    """Place of an experiment in a portfolio plan."""

    RUNNING = "running"
    QUEUED = "queued"
    DECIDED = "decided"
