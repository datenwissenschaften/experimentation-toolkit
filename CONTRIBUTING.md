# Contributing

Issues and pull requests are welcome.

## Checks

Run what CI runs before you open a pull request (Python 3.12):

```bash
python -m pip install -e '.[dev]'
ruff check .
ruff format --check .
mypy
pytest --cov=src --cov-report=term-missing
```

CI also executes the example notebook:

```bash
python -m pip install -e '.[examples]'
python - <<'PY'
from pathlib import Path
import nbformat
from nbclient import NotebookClient

path = Path("examples/game_onboarding.ipynb")
notebook = nbformat.read(path, as_version=4)
NotebookClient(
    notebook,
    timeout=600,
    kernel_name="python3",
    resources={"metadata": {"path": str(path.parent)}},
).execute()
PY
```

If you change the documentation, build it strictly:

```bash
uvx --from zensical==0.1.5 --with mkdocstrings-python==2.0.11 zensical build --config-file docs-site/mkdocs.yml --clean --strict
```

## Conventions

The project follows [Kanso](https://github.com/datenwissenschaften/kanso):

- Small pull requests, one change each.
- Tests first: write the Gherkin scenario in [tests/features](tests/features) with pytest-bdd, see it fail, make it pass, then refactor.
- [Conventional Commits](https://www.conventionalcommits.org/), for example `feat(decision): ...` or `fix: ...`.
- Note user-facing changes in [CHANGELOG.md](CHANGELOG.md) under Unreleased.
