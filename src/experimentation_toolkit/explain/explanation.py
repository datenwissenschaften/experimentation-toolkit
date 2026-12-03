"""Stakeholder explanations built deterministically from a verdict."""

from experimentation_toolkit.decision.models import ExperimentVerdict
from experimentation_toolkit.explain.wording import evidence, movement
from experimentation_toolkit.models.core import ToolkitModel
from experimentation_toolkit.models.enums import Verdict
from experimentation_toolkit.models.results import SRMResult
from experimentation_toolkit.planning.models import PlannedExperiment


class Explanation(ToolkitModel):
    """What was tested, what won, how sure we are and what comes next."""

    headline: str
    tested: str
    outcome: str
    certainty: str
    next_step: str

    def to_markdown(self) -> str:
        """The explanation as a short Markdown brief."""
        return (
            f"**{self.headline}**\n\n"
            f"- **What we tested:** {self.tested}\n"
            f"- **What happened:** {self.outcome}\n"
            f"- **How sure we are:** {self.certainty}\n"
            f"- **What comes next:** {self.next_step}\n"
        )


def _tested(verdict: ExperimentVerdict) -> str:
    guardrails = [metric.metric for metric in verdict.guardrails]
    noun = "guardrail" if len(guardrails) == 1 else "guardrails"
    watched = f", with the {noun} {', '.join(guardrails)}" if guardrails else ""
    return (
        f"{verdict.experiment}: the challenger {verdict.treatment} against the control "
        f"{verdict.control}, decided on {verdict.primary.metric}{watched}."
    )


def _keep_going(verdict: ExperimentVerdict, plan: PlannedExperiment | None) -> str:
    if plan is None:
        return "Keep it running until each arm reaches its planned sample size."
    if plan.weeks_to_decision is None:
        return (
            "At current traffic it cannot decide within the data window: stop it and test "
            "a bolder challenger."
        )
    if plan.weeks_to_decision == 0.0:
        return (
            f"It has its planned sample, so any effect is smaller than the one worth finding: "
            f"keep {verdict.control} and test a bolder challenger."
        )
    return (
        f"Keep it running: about {plan.weeks_to_decision:.1f} more weeks to reach "
        f"{plan.needed_per_arm:,} per arm."
    )


def _mismatch(verdict: ExperimentVerdict, srm: SRMResult) -> Explanation:
    return Explanation(
        headline=f"{verdict.experiment}: no result, the traffic split is off",
        tested=_tested(verdict),
        outcome=(
            "The arms did not get their planned share of traffic (sample ratio mismatch, "
            f"p = {srm.p_value:.2g}), so their numbers cannot be compared."
        ),
        certainty="None yet: a broken split can fake or hide any effect.",
        next_step="Fix the assignment or its logging, then restart the experiment.",
    )


def _too_early(verdict: ExperimentVerdict, plan: PlannedExperiment | None) -> Explanation:
    return Explanation(
        headline=f"{verdict.experiment}: too early to tell",
        tested=_tested(verdict),
        outcome="Not enough data yet: an arm is still below its minimum sample.",
        certainty="No conclusion is possible yet.",
        next_step=_keep_going(verdict, plan),
    )


def explain_verdict(verdict: ExperimentVerdict, *, plan: PlannedExperiment | None) -> Explanation:
    """Explain a verdict in plain language, with the plan's timing when one is given.

    The text follows from the numbers alone, so the same verdict always reads the same.
    """
    if plan is not None and plan.name != verdict.experiment:
        raise ValueError("the plan must belong to the explained experiment")
    primary = verdict.primary
    if primary.verdict is Verdict.MISMATCH and verdict.srm is not None:
        return _mismatch(verdict, verdict.srm)
    result = primary.result
    if result is None:
        return _too_early(verdict, plan)
    moved = f"{verdict.treatment} {movement(primary, result)}"
    vetoed = ", ".join(verdict.vetoed_by)
    if primary.verdict is Verdict.BETTER and vetoed:
        headline = f"{verdict.experiment}: {verdict.control} stays, a guardrail got worse"
        outcome = f"{moved}, but {vetoed} got worse, so it does not ship."
        next_step = (
            f"Keep {verdict.control} and write a challenger that keeps the gain without "
            f"hurting {vetoed}."
        )
    elif verdict.winner == verdict.treatment:
        headline = f"{verdict.experiment}: {verdict.treatment} wins"
        outcome = f"{moved}."
        next_step = (
            f"Ship {verdict.treatment} to everyone and delete the {verdict.control} code path."
        )
    elif verdict.winner == verdict.control:
        headline = f"{verdict.experiment}: {verdict.control} stays, {verdict.treatment} did worse"
        outcome = f"{moved}, which is worse."
        next_step = (
            f"Keep {verdict.control}, delete the {verdict.treatment} code path and write a "
            "new challenger."
        )
    else:
        headline = f"{verdict.experiment}: no clear winner yet"
        outcome = f"{moved}, which chance alone could explain."
        next_step = _keep_going(verdict, plan)
    return Explanation(
        headline=headline,
        tested=_tested(verdict),
        outcome=outcome,
        certainty=evidence(verdict, primary, result),
        next_step=next_step,
    )
