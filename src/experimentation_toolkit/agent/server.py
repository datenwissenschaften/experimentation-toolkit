"""MCP server that lets an agent plan, judge and explain experiments."""

from collections.abc import Callable
from functools import wraps
from typing import Annotated

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import AwareDatetime, Field

from experimentation_toolkit.agent.inputs import MetricData, evidence
from experimentation_toolkit.decision import ExperimentVerdict, judge_experiment
from experimentation_toolkit.diagnostics import check_sample_ratio_mismatch
from experimentation_toolkit.explain import Explanation, explain_verdict
from experimentation_toolkit.models.enums import AlternativeHypothesis, CorrectionMethod, MDEType
from experimentation_toolkit.models.results import ProportionSampleSizeResult
from experimentation_toolkit.planning import (
    ExperimentCandidate,
    PlanAssumptions,
    PlannedExperiment,
    PortfolioPlan,
    plan_portfolio,
)
from experimentation_toolkit.power import proportion_sample_size

INSTRUCTIONS = (
    "Agents propose, statistics decide, winners ship. Size a test before it starts, plan "
    "which experiments run together, judge running experiments only through judge_experiment "
    "and report results with explain_result. Never declare a winner the verdict does not name."
)
PURE = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)

server = MCPServer(name="experimentation-toolkit", instructions=INSTRUCTIONS)


def _rejects_invalid_input[**P, R](tool: Callable[P, R]) -> Callable[P, R]:
    # the toolkit raises ValueError for input it rejects; the agent must read why to fix it
    @wraps(tool)
    def checked(*args: P.args, **kwargs: P.kwargs) -> R:
        try:
            return tool(*args, **kwargs)
        except ValueError as error:
            raise ToolError(str(error)) from error

    return checked


@server.tool(name="size_experiment", annotations=PURE)
@_rejects_invalid_input
def size_experiment(
    baseline_rate: Annotated[float, Field(description="Current rate, such as 0.2 plays per visit")],
    minimum_detectable_effect: Annotated[float, Field(description="Smallest change worth finding")],
    mde_type: MDEType,
    alpha: float,
    power: float,
) -> ProportionSampleSizeResult:
    """Size a two-sided, evenly split test of a rate: exposures needed per arm."""
    return proportion_sample_size(
        baseline_rate=baseline_rate,
        minimum_detectable_effect=minimum_detectable_effect,
        mde_type=mde_type,
        alpha=alpha,
        power=power,
        allocation_ratio=1.0,
        alternative=AlternativeHypothesis.TWO_SIDED,
    )


@server.tool(name="plan_experiments", annotations=PURE)
@_rejects_invalid_input
def plan_experiments(
    candidates: list[ExperimentCandidate], assumptions: PlanAssumptions, now: AwareDatetime
) -> PortfolioPlan:
    """Plan which experiments run concurrently per surface, at which alpha, and which queue."""
    return plan_portfolio(candidates, assumptions=assumptions, now=now)


@server.tool(name="judge_experiment", annotations=PURE)
@_rejects_invalid_input
def judge(
    experiment: str,
    control: str,
    treatment: str,
    assignments: Annotated[dict[str, int], Field(description="Units assigned to each arm")],
    control_share: Annotated[float, Field(description="Planned share of the control arm")],
    metrics: Annotated[list[MetricData], Field(description="One primary metric and guardrails")],
    minimum_per_arm: Annotated[int, Field(ge=1)],
    correction: CorrectionMethod,
    alpha: float,
    srm_alpha: Annotated[float, Field(description="Threshold of the sample ratio check")],
) -> ExperimentVerdict:
    """Judge a running A/B test: sample ratio check, corrected verdicts and guardrail veto."""
    srm = check_sample_ratio_mismatch(
        observed_counts=assignments,
        expected_proportions={control: control_share, treatment: 1.0 - control_share},
        significance_level=srm_alpha,
    )
    return judge_experiment(
        experiment=experiment,
        control=control,
        treatment=treatment,
        metrics=[
            evidence(metric, minimum_per_arm=minimum_per_arm, confidence_level=1.0 - alpha)
            for metric in metrics
        ],
        srm=srm,
        correction=correction,
        alpha=alpha,
    )


@server.tool(name="explain_result", annotations=PURE)
@_rejects_invalid_input
def explain_result(verdict: ExperimentVerdict, plan: PlannedExperiment | None) -> Explanation:
    """Explain a verdict for stakeholders: what was tested, what won, how sure, what next."""
    return explain_verdict(verdict, plan=plan)


def main() -> None:
    """Serve the tools over stdio."""
    server.run()
