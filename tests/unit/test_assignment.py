from datetime import UTC, datetime

import pytest

from experimentation_toolkit import (
    hashed_variant,
    in_holdout,
    switchback_block,
    switchback_variant,
    unit_interval,
)

MUSIC_ROUND = "music_comet_courier_r1"
TAKES = ("current", "express_lane")


def test_unit_interval_is_a_stable_blake2b_draw() -> None:
    assert unit_interval("variant", MUSIC_ROUND, "visit-1") == pytest.approx(0.7424809308128001)


def test_hashed_variants_are_stable_across_releases() -> None:
    assigned = [
        hashed_variant(experiment=MUSIC_ROUND, variants=TAKES, unit=f"visit-{index}")
        for index in range(6)
    ]
    assert assigned == [
        "express_lane",
        "express_lane",
        "current",
        "express_lane",
        "current",
        "current",
    ]


def test_switchback_block_is_numbered_from_the_epoch() -> None:
    block = switchback_block(datetime(2026, 12, 3, 20, 15, tzinfo=UTC), minutes=30)
    assert block.index == 997_960
    assert block.start == datetime(2026, 12, 3, 20, 0, tzinfo=UTC)


def test_switchback_order_is_seeded_per_cycle() -> None:
    first = switchback_block(datetime(2026, 12, 3, 20, 15, tzinfo=UTC), minutes=30)
    shown = [
        switchback_variant(
            experiment="title_style",
            variants=("facts", "challenge"),
            block=first.model_copy(update={"index": first.index + offset}),
        )
        for offset in range(4)
    ]
    assert shown == ["facts", "challenge", "facts", "challenge"]


@pytest.mark.parametrize(
    "variants", [("current",), ("current", "current"), ("current", "")], ids=str
)
def test_variants_must_be_two_or_more_distinct_names(variants: tuple[str, ...]) -> None:
    with pytest.raises(ValueError, match="variant"):
        hashed_variant(experiment=MUSIC_ROUND, variants=variants, unit="visit-1")


def test_parts_with_the_separator_are_rejected() -> None:
    with pytest.raises(ValueError, match="collide"):
        unit_interval("variant", "music|round", "visit-1")


def test_holdout_share_must_leave_units_to_learn_from() -> None:
    with pytest.raises(ValueError, match="nothing to learn"):
        in_holdout(surface="arcade", unit="visit-1", share=1.0)


def test_empty_holdout_holds_nothing_out() -> None:
    assert not in_holdout(surface="arcade", unit="visit-1", share=0.0)
