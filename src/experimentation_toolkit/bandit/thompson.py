"""Thompson-sampling shares for arms that earn a reward per unit of exposure."""

from collections.abc import Sequence

import numpy as np
import numpy.typing as npt
from pydantic import Field

from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.validation.inputs import (
    validate_positive_integer,
    validate_probability,
)

_PRIOR_SHAPE = 1.0
_CREDIBLE_PERCENTILES = (2.5, 97.5)


class ArmEvidence(ToolkitModel):
    """What one arm earned so far."""

    arm: str = Field(min_length=1)
    reward: float = Field(ge=0.0, description="Total reward, such as frames saved")
    events: int = Field(ge=0, description="Rewarding events, such as improvements found")
    exposure: float = Field(gt=0.0, description="Exposure, such as worker seconds")


class ArmAllocation(ToolkitModel):
    """The share an arm gets and the posterior behind it."""

    arm: str
    share: float = Field(ge=0.0, le=1.0)
    probability_best: float = Field(ge=0.0, le=1.0)
    rate_mean: float = Field(ge=0.0)
    rate_lower: float = Field(ge=0.0, description="2.5th posterior percentile of the rate")
    rate_upper: float = Field(ge=0.0, description="97.5th posterior percentile of the rate")


def _clump(evidence: Sequence[ArmEvidence]) -> float:
    events = sum(item.events for item in evidence)
    reward = sum(item.reward for item in evidence)
    return max(1.0, reward / events) if events else 1.0


def _rate_draws(
    evidence: Sequence[ArmEvidence], prior_exposure: float, draws: int, rng: np.random.Generator
) -> npt.NDArray[np.float64]:
    clump = _clump(evidence)
    pooled = sum(item.reward for item in evidence) / sum(item.exposure for item in evidence)
    shape = np.array(
        [_PRIOR_SHAPE + (pooled * prior_exposure + item.reward) / clump for item in evidence]
    )
    rate = np.array([(prior_exposure + item.exposure) / clump for item in evidence])
    return rng.gamma(shape[:, None], 1.0 / rate[:, None], size=(len(evidence), draws))


def thompson_allocation(
    evidence: Sequence[ArmEvidence],
    *,
    minimum_share: float,
    prior_exposure: float,
    draws: int,
    rng: np.random.Generator,
) -> tuple[ArmAllocation, ...]:
    """Give each arm the floor plus its posterior probability of having the best rate.

    Each arm's reward rate per unit of exposure gets a Gamma posterior. Reward arrives in
    clumps of the average reward per event, which widens the posterior for lumpy rewards.
    The prior is worth ``prior_exposure`` units at the pooled rate of all arms, so a new
    arm starts at the average instead of at zero. ``minimum_share`` keeps every arm
    explored; the rest is split by the share of ``draws`` in which an arm was best.
    """
    if not evidence:
        raise ValueError("an allocation needs at least one arm")
    arms = [item.arm for item in evidence]
    if len(arms) != len(set(arms)):
        raise ValueError("arm names must be unique")
    minimum_share = validate_probability(minimum_share, "minimum_share")
    if minimum_share * len(arms) > 1.0:
        raise ValueError(f"a floor of {minimum_share} for each of {len(arms)} arms exceeds 1")
    if not np.isfinite(prior_exposure) or prior_exposure <= 0.0:
        raise ValueError("prior_exposure must be finite and greater than zero")
    draws = validate_positive_integer(draws, "draws")
    sampled = _rate_draws(evidence, prior_exposure, draws, rng)
    best = np.bincount(sampled.argmax(axis=0), minlength=len(arms)) / draws
    lower, upper = np.percentile(sampled, _CREDIBLE_PERCENTILES, axis=1)
    spread = 1.0 - minimum_share * len(arms)
    return tuple(
        ArmAllocation(
            arm=arm,
            share=minimum_share + spread * float(best[index]),
            probability_best=float(best[index]),
            rate_mean=float(sampled[index].mean()),
            rate_lower=float(lower[index]),
            rate_upper=float(upper[index]),
        )
        for index, arm in enumerate(arms)
    )
