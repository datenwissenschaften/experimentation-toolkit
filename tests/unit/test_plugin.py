import json
from pathlib import Path

import pytest

from experimentation_toolkit import __version__

ROOT = Path(__file__).parents[2]
SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))


def _frontmatter(path: Path) -> dict[str, str]:
    _, header, _ = path.read_text(encoding="utf-8").split("---\n", 2)
    return dict(line.split(": ", 1) for line in header.strip().splitlines())


def test_the_plugin_ships_the_four_loop_skills() -> None:
    assert [path.parent.name for path in SKILLS] == [
        "explain-results",
        "plan-and-decide",
        "ship-and-clean-up",
        "write-challengers",
    ]


@pytest.mark.parametrize("path", SKILLS, ids=lambda path: path.parent.name)
def test_every_skill_names_itself_and_says_when_to_use_it(path: Path) -> None:
    frontmatter = _frontmatter(path)
    assert frontmatter["name"] == path.parent.name
    assert "Use when" in frontmatter["description"]
    assert "RetroSpeedLab" in path.read_text(encoding="utf-8")


def test_the_marketplace_lists_the_plugin() -> None:
    marketplace = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    assert [entry["name"] for entry in marketplace["plugins"]] == [plugin["name"]]


def test_the_plugin_runs_the_server_of_its_own_release() -> None:
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
    server = plugin["mcpServers"]["experimentation-toolkit"]
    assert plugin["version"] == __version__
    assert f"experimentation-toolkit[agent]=={__version__}" in server["args"]
