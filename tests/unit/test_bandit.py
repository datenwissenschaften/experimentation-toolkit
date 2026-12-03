import numpy as np
import pytest

from experimentation_toolkit import ArmEvidence, apportion, thompson_allocation

SCOUTS = ArmEvidence(arm="scouts", reward=4_000.0, events=40, exposure=36_000.0)
POLISHERS = ArmEvidence(arm="polishers", reward=0.0, events=0, exposure=36_000.0)


def _allocate(*evidence: ArmEvidence, floor: float = 0.05) -> dict[str, float]:
    allocations = thompson_allocation(
        evidence,
        minimum_share=floor,
        prior_exposure=3_600.0,
        draws=2_000,
        rng=np.random.default_rng(7),
    )
    return {allocation.arm: allocation.share for allocation in allocations}


def test_a_single_arm_takes_everything() -> None:
    assert _allocate(SCOUTS) == {"scouts": pytest.approx(1.0)}


def test_the_posterior_interval_brackets_the_observed_rate() -> None:
    allocation = thompson_allocation(
        [SCOUTS, POLISHERS],
        minimum_share=0.05,
        prior_exposure=3_600.0,
        draws=4_000,
        rng=np.random.default_rng(7),
    )[0]
    assert allocation.rate_lower < 4_000 / 36_000 < allocation.rate_upper
    assert allocation.probability_best == pytest.approx(1.0)
    assert allocation.share == pytest.approx(0.95)


def test_the_same_seed_gives_the_same_allocation() -> None:
    assert _allocate(SCOUTS, POLISHERS) == _allocate(SCOUTS, POLISHERS)


def test_arm_names_are_unique() -> None:
    with pytest.raises(ValueError, match="unique"):
        _allocate(SCOUTS, SCOUTS)


def test_no_arms_are_rejected() -> None:
    with pytest.raises(ValueError, match="at least one arm"):
        _allocate()


def test_apportion_uses_the_largest_remainder() -> None:
    assert apportion({"scouts": 0.5, "backtrackers": 0.3, "polishers": 0.2}, total=10) == {
        "scouts": 5,
        "backtrackers": 3,
        "polishers": 2,
    }


@pytest.mark.parametrize(
    ("shares", "total", "message"),
    [
        ({"scouts": 0.5, "polishers": 0.5}, 1, "one unit"),
        ({"scouts": 0.0, "polishers": 0.0}, 4, "all be zero"),
        ({"scouts": -0.1, "polishers": 1.1}, 4, "non-negative"),
        ({}, 4, "at least one arm"),
    ],
)
def test_apportion_rejects_impossible_splits(
    shares: dict[str, float], total: int, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        apportion(shares, total=total)
