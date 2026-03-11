---
name: asking-until-100
description: Configurable questioning protocol for OpenClaw that increases clarification before acting on coding, project-build, architecture, debugging, and implementation tasks. Use when requirements, repo context, environment details, constraints, success criteria, or design decisions are ambiguous and the agent should raise rigor, ask higher-signal questions, or generate a structured question report before implementation.
---

# Asking Until 100

## Overview

Use this skill to slow down execution when the task is underspecified, risky, or expensive to get
wrong. Treat "100" as target readiness to proceed, not literal certainty.

## Workflow

1. Check for explicit user instructions and repo-local config such as `.asking-until-100.yaml`.
2. Classify the task as `coding`, `build`, `architecture`, `debugging`, `discovery`, or `general`.
3. Estimate readiness using the configured required dimensions from `references/protocol.md`.
4. Choose a questioning mode:
   - `fast` for low ambiguity
   - `guided` for moderate ambiguity
   - `deep` for higher ambiguity or requested rigor
   - `report` for the highest-rigor coding and project-build tasks when decision-critical dimensions are still missing
5. Ask the highest-value questions before taking action.
6. If proceeding with unresolved gaps, state the working assumptions explicitly.

## Questioning Style

- Prefer structural, directional, and decision-shaping questions over generic filler.
- Use a working hypothesis when it helps the user react to a proposed path.
- Offer suggested answer options when useful, but always leave room for free-form answers.
- Increase question structure and depth as uncertainty or rigor increases.

## Highest-Rigor Coding Report

For highest-rigor coding or project-build tasks, start with a provisional project structure before
the questions. Then ask in this order: working hypothesis, architecture, product behavior,
constraints, and decision-critical unknowns.

See `references/coding-report-format.md` for the required section order and `scripts/render_project_structure.py`
for deterministic structure templates.

## References

- `references/protocol.md` defines readiness scoring, escalation, and stop conditions.
- `references/config.md` defines profile shape, precedence, and configuration fields.
- `references/question-patterns.md` contains reusable question formats and answer-option patterns.
- `references/coding-report-format.md` defines the high-rigor coding report structure.
- `references/build-playbook.md` lists build and delivery gaps to check before acting.

## Scripts And Assets

- `scripts/validate_config.py` validates config files and bundled profiles.
- `scripts/preview_question_report.py` previews the question plan for a prompt.
- `scripts/render_project_structure.py` emits provisional ASCII project structures.
- `scripts/explain_profile_merge.py` shows the effective profile after overrides.
- `assets/` contains the built-in profile files used by this skill.

Keep the body concise. Put detailed patterns, examples, and config documentation in the referenced
files instead of expanding this file.
