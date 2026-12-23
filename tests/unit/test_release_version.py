import json
import tomllib
from pathlib import Path

import experimentation_toolkit

ROOT = Path(__file__).parents[2]
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]


def test_the_package_reports_its_released_version() -> None:
    assert experimentation_toolkit.__version__ == VERSION


def test_the_claude_plugin_starts_the_released_mcp_server() -> None:
    plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert plugin["version"] == VERSION
    server = plugin["mcpServers"]["experimentation-toolkit"]
    assert f"experimentation-toolkit[agent]=={VERSION}" in server["args"]
