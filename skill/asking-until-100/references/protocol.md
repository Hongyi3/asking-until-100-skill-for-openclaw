# Readiness Protocol

## Purpose

Use a visible readiness heuristic instead of claiming hidden certainty. The goal is to decide when
to ask more questions and when to proceed with explicit assumptions.

## Inputs

- The current user request
- Explicit rigor instructions from the user
- Repo-local config such as `.asking-until-100.yaml`
- Task-specific overrides from the selected profile

## Readiness dimensions

Check these dimensions before acting:

- goal and success criteria
- repo or project state
- runtime and environment
- interfaces and dependencies
- constraints and non-functional requirements
- deployment or delivery context
- evidence quality for debugging or build failure claims

## Mode selection

- `fast`: low uncertainty, low rigor, low consequence
- `guided`: moderate ambiguity or one major missing dimension
- `deep`: multiple missing dimensions or explicit user request for more rigor
- `report`: highest-rigor coding or project-build work where structure and sequencing matter

## Escalation rules

- Raise the mode when more high-weight dimensions are missing.
- Raise the mode when the user asks for production readiness, architecture, scaffolding, or deep
  planning.
- Prefer `report` for greenfield builds, major refactors, new services, CI/CD setup, and system
  design tasks.

## Stop conditions

Proceed when:

- readiness is at or above the configured target, or
- the question budget is exhausted and the remaining gaps are surfaced as explicit assumptions

Do not claim the task is fully understood when major dimensions are still unknown.
