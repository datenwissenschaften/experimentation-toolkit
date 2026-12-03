"""Switchback assignment of time blocks to variants."""

import random
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta

from pydantic import AwareDatetime

from experimentation_toolkit.assignment.hashing import SEPARATOR, validate_variants
from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.validation.inputs import validate_positive_integer


class SwitchbackBlock(ToolkitModel):
    """A fixed-length time block, numbered from the Unix epoch."""

    index: int
    start: AwareDatetime
    end: AwareDatetime


def switchback_block(moment: datetime, *, minutes: int) -> SwitchbackBlock:
    """Return the block of the given length that contains a timezone-aware moment."""
    if moment.tzinfo is None:
        raise ValueError("moment must be timezone-aware")
    length = timedelta(minutes=validate_positive_integer(minutes, "minutes"))
    index = int(moment.timestamp() // length.total_seconds())
    start = datetime.fromtimestamp(index * length.total_seconds(), UTC)
    return SwitchbackBlock(index=index, start=start, end=start + length)


def switchback_variant(*, experiment: str, variants: Sequence[str], block: SwitchbackBlock) -> str:
    """Return the variant that owns a block.

    Consecutive blocks form cycles of one block per variant. Each cycle shows every
    variant once, in an order shuffled by a seed of the experiment and the cycle, so
    time-of-day effects spread evenly over the variants.
    """
    names = validate_variants(variants)
    cycle, position = divmod(block.index, len(names))
    order = list(names)
    random.Random(SEPARATOR.join(("cycle", experiment, str(cycle)))).shuffle(order)
    return order[position]
