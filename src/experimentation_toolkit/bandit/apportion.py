"""Whole units from fractional shares."""

from collections.abc import Mapping

import numpy as np

from experimentation_toolkit.validation.inputs import validate_positive_integer


def apportion(shares: Mapping[str, float], *, total: int) -> dict[str, int]:
    """Split ``total`` whole units by ``shares``, at least one unit for every arm.

    After one unit each, the rest follows the shares by the largest-remainder method,
    so the counts always add up to ``total``.
    """
    total = validate_positive_integer(total, "total")
    if not shares:
        raise ValueError("shares must name at least one arm")
    if total < len(shares):
        raise ValueError(f"{total} units cannot give each of {len(shares)} arms one unit")
    if any(not np.isfinite(share) or share < 0.0 for share in shares.values()):
        raise ValueError("shares must be finite and non-negative")
    weight = sum(shares.values())
    if weight <= 0.0:
        raise ValueError("shares must not all be zero")
    ideal = {arm: (total - len(shares)) * share / weight for arm, share in shares.items()}
    counts = {arm: 1 + int(value) for arm, value in ideal.items()}
    remainders = sorted(ideal, key=lambda arm: ideal[arm] - int(ideal[arm]), reverse=True)
    for arm in remainders[: total - sum(counts.values())]:
        counts[arm] += 1
    return counts
