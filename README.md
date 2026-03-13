# asking until 100%

`asking until 100%` is the source repository for the public OpenClaw skill
`asking-until-100`.

The skill biases OpenClaw toward asking better questions before acting when a task is ambiguous,
risky, or structurally underspecified. It is built for coding, build, architecture, debugging, and
implementation-planning work where low-quality assumptions are expensive.

## What it does

- Raises clarification depth as uncertainty, requested rigor, or configured asking intensity rise.
- Produces structured, directional questions with a working hypothesis and suggested answers.
- Generates a repo-aware high-rigor report for coding and build tasks, starting with a provisional
  project structure.
- Defaults highest-rigor coding and build work to a blocking clarification gate until
  decision-critical unknowns are answered.

## What it does not do

- It does not expose or control hidden model confidence.
- It does not force a specific runtime model at execution time.
- It does not hard-enforce a question count or guarantee literal certainty.

This repo treats `gpt-5.4` with `xhigh` reasoning as the tuning target for bundled profiles, not a
runtime guarantee.

## Configuration surface

The installed skill reads `.asking-until-100.yaml` and supports partial overrides.

Core behavior fields:

- `asking_intensity`: optional `0-100` slider-like input that deterministically raises readiness and
  question budgets.
- `execution_gate`: optional `block | assumptions | ask`.
- `report_basis`: optional `repo_plus_prompt | prompt_only | template_first`.
- `repo_scan_max_depth`: optional positive integer for repo-aware scanning depth.

Explicit YAML values override values derived from `asking_intensity`.

## Default behavior

- Highest-rigor `coding` and `build` tasks default to `Execution Gate: block`.
- Other tasks default to `Execution Gate: assumptions`.
- High-rigor reports prefer `repo_plus_prompt`, meaning the skill inspects the current repo when it
  looks relevant and otherwise falls back to prompt-driven archetypes.

## Examples

The repo includes prompt and snapshot examples for four public scenarios:

- Greenfield coding report: `examples/prompts/coding-greenfield.txt`
- Existing repo refactor report: `examples/prompts/coding-existing-repo.txt`
- Highest-rigor build report: `examples/prompts/build-pipeline.txt`
- Assumptions-based guided build flow: `examples/golden/build-guided.txt`

Fixture repos for repo-aware testing live under `examples/fixtures/`.

## Releases

GitHub Releases are the canonical distribution channel for this project.

Each release publishes these assets:

- `asking-until-100.skill`
- `asking-until-100.skill.sha256`

Example download with GitHub CLI:

```bash
gh release download v1.0.0 --pattern asking-until-100.skill --pattern asking-until-100.skill.sha256
sha256sum -c asking-until-100.skill.sha256
```

If you prefer direct download, use the assets attached to the GitHub Release for the version you
want instead of downloading from the repository tree.

## Install

After downloading a release asset, use the packaged `asking-until-100.skill` artifact as the file
you install into your OpenClaw skills environment. The packaged skill is the supported release
artifact; the repository checkout is for development and contribution.

## Layout

- `skill/asking-until-100/`: installable skill payload
- `skill/asking-until-100/references/`: detailed model-facing protocol docs
- `skill/asking-until-100/scripts/`: deterministic preview, validation, and structure helpers
- `examples/`: prompts, configs, fixtures, and golden outputs
- `tools/`: repo-level tests, validation, and packaging helpers
- `docs/`: GitHub-facing product contract

## Validation

```bash
pytest -q
python3 tools/validate_skill.py skill/asking-until-100
python3 tools/package_skill.py skill/asking-until-100 dist
```

The local package command emits `dist/asking-until-100.skill`, which matches the release artifact
name published by GitHub Actions.

See `docs/product-contract.md` for the public behavior contract and `skill/asking-until-100/SKILL.md`
for the installable skill instructions.
