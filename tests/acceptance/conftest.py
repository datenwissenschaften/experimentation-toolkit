from typing import Any

import pytest
from pytest_bdd import parsers, then


@pytest.fixture
def context() -> dict[str, Any]:
    return {}


@then(parsers.parse('the toolkit refuses with "{message}"'))
def refuses(context: dict[str, Any], message: str) -> None:
    assert message in context["error"]
