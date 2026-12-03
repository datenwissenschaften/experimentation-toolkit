"""Thompson-sampling allocation with a floor, and whole-unit apportionment."""

from experimentation_toolkit.bandit.apportion import apportion
from experimentation_toolkit.bandit.thompson import ArmAllocation, ArmEvidence, thompson_allocation

__all__ = ["ArmAllocation", "ArmEvidence", "apportion", "thompson_allocation"]
