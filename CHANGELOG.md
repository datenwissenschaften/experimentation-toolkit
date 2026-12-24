# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.3] - 2026-12-24

### Changed

- The README and the docs show only what you need to try, use or build on it.

## [0.4.2] - 2026-12-24

### Fixed

- The Claude Code plugin starts the released MCP server again; it still pinned 0.3.0. A test keeps the plugin, `__version__` and the package version in step.
- The README and the docs match the code: how Shorts hooks are scored, where assignment runs and the music round's surface and alpha.

## [0.4.1] - 2026-12-24

### Changed

- The README and the docs speak in the RetroSpeedLab AI's voice: shorter, plainer, with a game and steampunk lab flavour.

## [0.4.0] - 2026-12-23

### Added

- `judge_experiment(..., north_star=...)`: the product's goal metric, which every judged experiment must measure. It is the primary metric unless another metric is marked primary; then it is a guardrail, so a win on clicks that costs game plays is vetoed.
- A documentation site at [docs.datenwissenschaften.com](https://docs.datenwissenschaften.com/experimentation-toolkit/) with a getting-started guide, the concepts, an API reference generated from the code and the RetroSpeedLab case study.
- This changelog, a security policy and a contributing guide.

## [0.3.0] - 2026-12-03

### Added

- Hashed assignment, hashed holdouts and switchback blocks: `hashed_variant`, `in_holdout`, `switchback_block`, `switchback_variant`.
- `judge_experiment`: verdicts gated by the sample ratio check, corrected with Bonferroni, Holm or Benjamini-Hochberg, with a guardrail veto.
- `plan_portfolio` and `choose_primary_metric`: which experiments run together per surface, at which alpha, and which queue.
- `thompson_allocation` with a minimum share, and `apportion` into whole units.
- `detect_harm`: sequential before/after monitoring of a deploy.
- `explain_verdict`: deterministic explanations for stakeholders.
- The MCP server `experimentation-toolkit-mcp` (extra `agent`) with `size_experiment`, `plan_experiments`, `judge_experiment` and `explain_result`.
- A Claude Code plugin with the skills `write-challengers`, `plan-and-decide`, `ship-and-clean-up` and `explain-results`.

### Changed

- The README leads with the agent loop and RetroSpeedLab as the production user; its example runs as a test.

## [0.2.0] - 2026-11-16

### Added

- One-sided group-sequential monitoring with Lan-DeMets alpha spending: exact O'Brien-Fleming and Pocock type boundaries (`group_sequential_boundaries`, `alpha_spent`) and `analyze_sequential_continuous`, which stops at the first crossing.

## [0.1.0] - 2026-11-15

### Added

- Analysis of proportions (pooled score test, Newcombe interval) and of means (Welch's t-test).
- Sample size and achieved power for proportions.
- The sample ratio mismatch check and multiple-testing correction (Bonferroni, Holm, Benjamini-Hochberg).
- Immutable, typed Pydantic models for every input and result.
- An executable example notebook with synthetic data.
- Releases to PyPI through trusted publishing.

[Unreleased]: https://github.com/datenwissenschaften/experimentation-toolkit/compare/v0.3.0...HEAD
[0.3.0]: https://github.com/datenwissenschaften/experimentation-toolkit/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/datenwissenschaften/experimentation-toolkit/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/datenwissenschaften/experimentation-toolkit/releases/tag/v0.1.0
