# Readiness Protocol

## Purpose

Use a visible readiness heuristic instead of claiming hidden certainty. The goal is to decide when
to ask more questions and when to proceed with explicit assumptions.

## Inputs

- The current user request
- Explicit rigor instructions from the user
- Repo-local config such as `.asking-until-100.yaml`
- Task-specific overrides from the selected profile

## Canonical readiness dimensions

Check these dimensions before acting:

- goal and success criteria
- repo or project state
- architecture, boundaries, interfaces, dependencies, and data flow
- runtime, environment, package manager, deploy target, CI provider, and rollback context
- constraints, tradeoffs, scale, secrets, and timeline pressure
- evidence quality for debugging or build failure claims

## Mode selection

- `fast`: low uncertainty, low rigor, low consequence
- `guided`: moderate ambiguity or one important missing dimension
- `deep`: multiple missing dimensions or explicit user request for more rigor
- `report`: highest-rigor coding or project-build work where required dimensions are still missing and structure matters

## Escalation rules

- Raise the mode when more high-weight dimensions are missing.
- Raise the mode when the configured target readiness remains unmet after evaluating the prompt.
- Prefer `report` for highest-rigor coding or build tasks where repo state, interfaces, product scope,
  deployment context, or other decision-critical dimensions are still unclear.

## Stop conditions

Proceed when:

- readiness is at or above the configured target, or
- the question budget is exhausted and the remaining gaps are surfaced as explicit assumptions

Do not claim the task is fully understood when major dimensions are still unknown.
