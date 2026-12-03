import re
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

README = (Path(__file__).parents[2] / "README.md").read_text(encoding="utf-8")


def test_the_readme_example_prints_the_documented_explanation() -> None:
    code = re.search(r"```python\n(.*?)```", README, re.DOTALL)
    shown = re.search(r"```text\n(\*\*.*?)```", README, re.DOTALL)
    assert code is not None and shown is not None
    printed = StringIO()
    with redirect_stdout(printed):
        exec(code.group(1), {})
    assert printed.getvalue().strip() == shown.group(1).strip()
