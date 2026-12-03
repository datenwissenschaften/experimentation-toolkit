import sys
from pathlib import Path
from typing import Any

import anyio
from mcp import Client, StdioServerParameters
from mcp.types import CallToolResult, ListToolsResult
from pytest_bdd import given, parsers, scenarios, then, when

from experimentation_toolkit.agent.server import server

scenarios("agent.feature")

NOW = "2026-12-03T09:00:00+00:00"
ENTRY_POINT = Path(sys.executable).parent / "experimentation-toolkit-mcp"


def _call(name: str, arguments: dict[str, Any]) -> CallToolResult:
    async def call() -> CallToolResult:
        async with Client(server) as client:
            return await client.call_tool(name, arguments)

    return anyio.run(call)


def _structured(result: CallToolResult) -> dict[str, Any]:
    assert not result.is_error, result.content
    assert result.structured_content is not None
    return result.structured_content


@given(
    parsers.parse(
        'the music round "{experiment}" of Pip Express with the takes "{control}" and "{treatment}"'
    )
)
def music_round(context: dict[str, Any], experiment: str, control: str, treatment: str) -> None:
    context.update(experiment=experiment, control=control, treatment=treatment)


@given(
    parsers.parse(
        '{visits:d} visits heard each take, and "{treatment}" was kept {kept:d} times '
        "against {control_kept:d}"
    )
)
def plays(
    context: dict[str, Any], visits: int, treatment: str, kept: int, control_kept: int
) -> None:
    context.update(visits=visits, kept=kept, control_kept=control_kept)


def _kept_rate(context: dict[str, Any], primary: bool) -> dict[str, Any]:
    return {
        "kind": "proportion",
        "name": "kept_rate" if primary else "muted_rate",
        "better": "higher",
        "primary": primary,
        "control_successes": context["control_kept"],
        "control_total": context["visits"],
        "treatment_successes": context["kept"],
        "treatment_total": context["visits"],
    }


def _judge(context: dict[str, Any], metrics: list[dict[str, Any]]) -> CallToolResult:
    visits = context["visits"]
    return _call(
        "judge_experiment",
        {
            "experiment": context["experiment"],
            "control": context["control"],
            "treatment": context["treatment"],
            "assignments": {context["control"]: visits, context["treatment"]: visits},
            "control_share": 0.5,
            "metrics": metrics,
            "minimum_per_arm": 200,
            "correction": "holm",
            "alpha": 0.05,
            "srm_alpha": 0.01,
        },
    )


@when("an agent connects over stdio")
def connects(context: dict[str, Any]) -> None:
    async def listed() -> ListToolsResult:
        parameters = StdioServerParameters(command=str(ENTRY_POINT), args=[])
        async with Client(parameters) as client:
            return await client.list_tools()

    context["tools"] = anyio.run(listed).tools


@when(
    parsers.parse(
        "an agent sizes a test of a {rate:d} percent play rate for a {lift:d} percent relative lift"
    )
)
def sizes(context: dict[str, Any], rate: int, lift: int) -> None:
    context["sized"] = _structured(
        _call(
            "size_experiment",
            {
                "baseline_rate": rate / 100,
                "minimum_detectable_effect": lift / 100,
                "mde_type": "relative",
                "alpha": 0.05,
                "power": 0.8,
            },
        )
    )


@when("the agent plans the experiments")
def plans(context: dict[str, Any]) -> None:
    rate = (context["kept"] + context["control_kept"]) / (2 * context["visits"])
    candidate = {
        "name": context["experiment"],
        "surface": "site",
        "exposures_per_arm_per_week": 2500.0,
        "gathered_per_arm": context["visits"],
        "minimum_per_arm": 200,
        "metrics": [
            {
                "name": "kept_rate",
                "metric_type": "proportion",
                "baseline": {"mean": rate, "standard_deviation": (rate * (1 - rate)) ** 0.5},
            }
        ],
        "primary": None,
        "winner": None,
    }
    assumptions = {
        "alpha": 0.05,
        "power": 0.8,
        "minimum_effect": 0.1,
        "horizon_weeks": 4,
        "window_weeks": 8,
        "switch_speedup": 1.5,
    }
    plan = _structured(
        _call(
            "plan_experiments", {"candidates": [candidate], "assumptions": assumptions, "now": NOW}
        )
    )
    context["plan"] = plan["experiments"][0]


@when("the agent judges the round")
def judges(context: dict[str, Any]) -> None:
    context["verdict"] = _structured(_judge(context, [_kept_rate(context, primary=True)]))


@when("the agent judges the round with a second primary metric")
def judges_two_primaries(context: dict[str, Any]) -> None:
    second = _kept_rate(context, primary=True) | {"name": "muted_rate"}
    context["failed"] = _judge(context, [_kept_rate(context, primary=True), second])


@when("the agent explains the result with its plan")
def explains(context: dict[str, Any]) -> None:
    context["explanation"] = _structured(
        _call("explain_result", {"verdict": context["verdict"], "plan": context["plan"]})
    )


@then(parsers.parse('it finds the tools "{names}"'))
def finds_tools(context: dict[str, Any], names: str) -> None:
    assert [tool.name for tool in context["tools"]] == names.split(", ")


@then("every tool is read-only")
def read_only(context: dict[str, Any]) -> None:
    assert all(tool.annotations.read_only_hint for tool in context["tools"])


@then(parsers.parse("it needs {visits:d} visits per arm"))
def needs(context: dict[str, Any], visits: int) -> None:
    assert context["sized"]["control_sample_size"] == visits


@then(parsers.parse('the explanation\'s headline is "{headline}"'))
def headline(context: dict[str, Any], headline: str) -> None:
    assert context["explanation"]["headline"] == headline


@then(parsers.parse('the verdict of "{metric}" is "{verdict}"'))
def verdict_of(context: dict[str, Any], metric: str, verdict: str) -> None:
    found = next(item for item in context["verdict"]["metrics"] if item["metric"] == metric)
    assert found["verdict"] == verdict


@then(parsers.parse('the tool reports the error "{message}"'))
def reports_error(context: dict[str, Any], message: str) -> None:
    assert context["failed"].is_error
    assert message in context["failed"].content[0].text
