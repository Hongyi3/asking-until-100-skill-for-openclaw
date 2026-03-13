# Product Contract

## Purpose

`asking-until-100` is an OpenClaw skill that raises the quality of clarification before execution.
It is designed to make the agent pause, model what is still missing, and ask structured,
high-signal questions before acting on coding, project-build, architecture, debugging, and related
planning tasks.

## Core product promise

The skill should:

1. Classify the task and estimate readiness with a visible heuristic instead of hidden certainty
   claims.
2. Increase question depth as uncertainty, rigor, or configured asking intensity increase.
3. Prefer structural, directional, and decision-shaping questions over generic filler.
4. Offer suggested answers while preserving a free-form path.
5. Suppress questions that can be answered directly from the repo.
6. Escalate high-rigor coding and build work into a structured report when decision-critical gaps
   remain.

## Public defaults

- Bundled profiles target `gpt-5.4` with `xhigh` reasoning as a tuning assumption only.
- `report_basis` defaults to `repo_plus_prompt`.
- Highest-rigor `coding` and `build` tasks default to `Execution Gate: block`.
- All other tasks default to `Execution Gate: assumptions`.
- The skill may still proceed with explicit assumptions when the configured gate or question budget
  allows it.

`block` is a protocol behavior, not a host-level permission system.

## High-rigor report contract

For highest-rigor coding and project-build tasks, the skill should emit a report in this order:

1. `Provisional Project Structure`
2. `Working Hypothesis`
3. `Architecture Questions`
4. `Product Questions`
5. `Constraint Questions`
6. `Decision-Critical Unknowns`

The `Working Hypothesis` section must include:

- the current working hypothesis
- execution gate summary
- blocking dimensions
- repo signal summary when repo inspection contributed useful context

The provisional structure is a hypothesis to validate, not a committed design.

## Repo-aware behavior

The skill should inspect the current workspace when it appears relevant and use that repo context
to:

- identify runtime, package manager, CI, deploy, and structural signals
- avoid asking questions whose answers are already discoverable locally
- generate a more realistic provisional structure for existing-repo tasks

When repo signals are weak or the task is clearly greenfield, the skill should fall back to prompt
and template inference instead of forcing the current workspace into the report.

## Scope boundaries

- Keep the installable skill lean and reference-driven.
- Put public documentation at the repo root or under `docs/`.
- Put model-facing protocol details in `SKILL.md` and `references/`.
- Add scripts only when they provide deterministic leverage or reusable structure.

## OpenClaw constraints

This repo is intentionally shaped around how OpenClaw skills work:

- Skill routing is driven primarily by `SKILL.md` frontmatter metadata.
- `SKILL.md` and `references/` guide model behavior but do not hard-enforce it.
- Scripts and assets are available resources, not automatically executed.
- The skill can bias model behavior but cannot guarantee literal certainty, exact model family,
  exact reasoning effort, or a fixed number of questions.
