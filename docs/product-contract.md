# Product Contract

## Purpose

`asking-until-100` is an OpenClaw skill that raises the quality of clarification before execution.
It should make the agent more likely to pause, model the missing information, and ask structured
questions before acting on coding and project-build tasks.

## Primary use cases

- Coding tasks with ambiguous requirements or incomplete repo context
- Project scaffolding and greenfield builds
- Architecture and integration planning
- Debugging tasks with missing logs, versions, repro steps, or environment details
- Build, CI, deploy, or packaging tasks where wrong assumptions are expensive

## Desired behavior

The skill should:

1. Classify the task type and likely risk profile.
2. Estimate readiness to proceed using a visible heuristic, not hidden certainty claims.
3. Ask more questions as uncertainty or requested rigor increases.
4. Prefer structural, directional, and high-signal questions over generic filler.
5. Phrase questions with a working hypothesis when useful.
6. Offer suggested answer options while preserving room for free-form replies.
7. Escalate high-rigor coding and build tasks into a structured question report.

## Highest-rigor coding behavior

For the highest-rigor coding and project-build tasks, the skill should produce a question report
that starts with a provisional project structure and then asks about:

1. Architecture and boundaries
2. Product behavior or user-facing requirements
3. Constraints, risks, and non-functional requirements
4. Unknowns that block implementation sequencing

The project structure is a provisional working hypothesis, not a committed design.

## OpenClaw constraints

This repo is intentionally designed around how OpenClaw skills actually work:

- Skill selection is driven primarily by `SKILL.md` frontmatter metadata.
- The body of `SKILL.md` is guidance, not executable enforcement.
- References, assets, and scripts are available resources, but they are not automatically loaded.
- The skill can bias model behavior but cannot hard-enforce a model family, reasoning mode, or
  exact number of questions.
- Model assumptions such as `gpt-5.4` with `xhigh` reasoning must be documented as tuning targets,
  not guaranteed runtime facts.

## Scope boundaries for this repo

- Keep the installable skill lean and reference-driven.
- Put human-facing GitHub docs at the repo root or under `docs/`.
- Put model-facing guidance inside `SKILL.md` and `references/`.
- Add scripts only when they provide deterministic leverage or reusable structure.

## Initial rollout policy

The initial implementation should favor explicit invocation and conservative triggering rather than
aggressive implicit activation. Over-triggering would make the skill feel intrusive before the
questioning heuristics are tuned on real usage.
