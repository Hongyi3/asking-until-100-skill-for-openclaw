# Asking Until 100

`asking-until-100` is an OpenClaw skill for high-stakes coding, build, architecture, debugging, and
implementation-planning work where bad assumptions are expensive.

It pushes the agent to inspect the repo first, expose a working hypothesis, and ask the highest
value questions before acting.

## Why Install It

- It turns vague "just do it" requests into directional, decision-shaping questions.
- It suppresses questions that the repo already answers.
- It escalates highest-rigor coding and build work into a structured report instead of pretending
  the task is already ready.
- It gives advanced OpenClaw users a controllable way to trade speed for rigor with
  `.asking-until-100.yaml`.

## Install In 60 Seconds

ClawHub is the primary install path.

```bash
npm i -g clawhub
clawhub install asking-until-100
```

Start a new OpenClaw session after install so the workspace skill is reloaded.

If you want an auditable artifact or need a fallback path, GitHub Releases remain the canonical
bundle source:

```bash
gh release download v1.0.0 --pattern asking-until-100.skill --pattern asking-until-100.skill.sha256
sha256sum -c asking-until-100.skill.sha256
```

## What It Changes

Without the skill, an agent often asks generic filler questions or starts implementing too early.

With the skill, the agent is biased toward:

- task classification: `coding`, `build`, `architecture`, `debugging`, `discovery`, `general`
- repo-aware readiness checks
- explicit execution gates: `block`, `assumptions`, `ask`
- structured question modes: `fast`, `guided`, `deep`, `report`

For highest-rigor coding and build work, the report order is always:

1. `Provisional Project Structure`
2. `Working Hypothesis`
3. `Architecture Questions`
4. `Product Questions`
5. `Constraint Questions`
6. `Decision-Critical Unknowns`

## Before / After

Prompt:

```text
Implement invoice exports in this existing repo without breaking the current API contract.
```

Typical weak behavior:

```text
What environment should I use?
What API shape do you want?
Should I preserve the current structure?
```

`asking-until-100` behavior in the fixture repo:

```text
Repo signals: repo:detected, shape:api-service, runtime:python, package-manager:poetry, environment:python:>=3.11, interfaces:http-api
Missing dimensions: product_behavior, timeline, success_criteria
```

That means the skill no longer asks about environment or interfaces because the repo already
reveals them.

## Best For

- implementing features in existing repos
- CI/CD and release pipeline work
- architecture or rollout planning with real repo context
- debugging tasks where evidence and constraints are underspecified
- teams that want the agent to be slower before high-risk execution

## Not For

- casual brainstorming where speed matters more than rigor
- simple one-shot tasks with obvious scope
- prompts where the user explicitly wants fast assumptions over clarification

## Configuration

The installed skill reads `.asking-until-100.yaml` and supports partial overrides.

Core fields:

- `asking_intensity`: `0-100`
- `execution_gate`: `block | assumptions | ask`
- `report_basis`: `repo_plus_prompt | prompt_only | template_first`
- `repo_scan_max_depth`: positive integer

Bundled profiles:

- `default-profile`
- `balanced`
- `coding-strict`
- `discovery-max`

See [docs/product-contract.md](docs/product-contract.md),
[skill/asking-until-100/references/config.md](skill/asking-until-100/references/config.md),
and [examples/configs](examples/configs).

## Proof

- repo-aware eval scenarios: [tools/test_eval_scenarios.py](tools/test_eval_scenarios.py)
- public benchmark notes: [docs/benchmark.md](docs/benchmark.md)
- release process: [docs/release.md](docs/release.md)
- changelog: [CHANGELOG.md](CHANGELOG.md)

## Repository Layout

- `skill/asking-until-100/`: installable skill payload
- `skill/asking-until-100/references/`: protocol and question-quality docs
- `skill/asking-until-100/scripts/`: deterministic preview, validation, and structure helpers
- `examples/`: prompts, configs, fixtures, and golden outputs
- `tools/`: validation, eval, packaging, and release tests
- `docs/`: public contract, benchmark, and release guidance

## Validate Locally

```bash
pytest -q
python3 tools/validate_skill.py skill/asking-until-100
python3 tools/package_skill.py skill/asking-until-100 dist
```

The package command emits `dist/asking-until-100.skill`, which matches the GitHub Release artifact.

## Contributing

Issues and PRs are welcome. Use the issue forms so prompt, repo context, expected output, actual
output, and verification evidence arrive in a format we can reproduce quickly.

Start with [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
