"""Deterministic hashed assignment of units to variants and holdouts."""

from collections.abc import Sequence
from hashlib import blake2b

from experimentation_toolkit.validation.inputs import validate_probability

_HASH_BYTES = 8
_HASH_SPAN = 1 << (8 * _HASH_BYTES)
SEPARATOR = "|"


def unit_interval(*parts: str) -> float:
    """Map the parts to a uniform number in [0, 1) with an 8-byte BLAKE2b digest.

    The same parts always map to the same number, on every machine and Python version.
    """
    if not parts or any(not part for part in parts):
        raise ValueError("unit_interval needs one or more non-empty parts")
    if any(SEPARATOR in part for part in parts):
        raise ValueError(f"parts must not contain {SEPARATOR!r}, or different parts could collide")
    digest = blake2b(SEPARATOR.join(parts).encode("utf-8"), digest_size=_HASH_BYTES).digest()
    return int.from_bytes(digest) / _HASH_SPAN


def validate_variants(variants: Sequence[str]) -> tuple[str, ...]:
    """Require two or more distinct, non-empty variant names."""
    names = tuple(variants)
    if len(names) < 2:
        raise ValueError("an experiment needs at least two variants")
    if any(not name for name in names) or len(set(names)) != len(names):
        raise ValueError("variant names must be non-empty and distinct")
    return names


def hashed_variant(*, experiment: str, variants: Sequence[str], unit: str) -> str:
    """Assign a unit, such as a visit, to one variant with equal probability.

    A unit keeps its variant for the life of the experiment, and experiments hash
    independently, so one unit's variants in two experiments are uncorrelated.
    """
    names = validate_variants(variants)
    return names[int(unit_interval("variant", experiment, unit) * len(names))]


def in_holdout(*, surface: str, unit: str, share: float) -> bool:
    """Return whether a unit belongs to the holdout that keeps the static behavior."""
    share = validate_probability(share, "share")
    if share == 1.0:
        raise ValueError("a holdout share of 1 would leave nothing to learn from")
    return unit_interval("holdout", surface, unit) < share
