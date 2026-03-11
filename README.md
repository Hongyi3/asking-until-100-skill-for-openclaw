# asking until 100%

`asking until 100%` is a GitHub-ready source repo for the installable OpenClaw skill
`asking-until-100`.

The skill is designed to make OpenClaw ask better questions before acting when the task is
ambiguous, risky, or structurally underspecified. The primary focus is coding, project-build,
architecture, debugging, and implementation planning work where low-quality assumptions are costly.

## What the skill is

- A prompt and behavior protocol for asking more clarifying questions before implementation.
- A configurable readiness model that maps uncertainty and rigor into question depth.
- A set of lightweight helper resources and scripts for shaping question reports and validating
  config profiles.

## What the skill is not

- It is not a runtime plugin that can force OpenClaw to always ask questions.
- It does not have direct access to hidden model confidence.
- It cannot guarantee that every invocation reaches literal certainty or a fixed number of
  questions.

The correct framing is: the skill teaches a model to follow a reusable questioning protocol and
gives it supporting resources to do that consistently.

## Naming

- Repo/display-friendly name: `asking until 100%`
- Installable skill id: `asking-until-100`
- Installed path target: `~/.openclaw/skills/asking-until-100/`

## Initial scope

- Define a realistic OpenClaw-facing product contract and operating constraints.
- Scaffold a lean installable skill folder.
- Implement the first skeleton of the readiness model, config profiles, and helper scripts.

## Structure

The repo keeps GitHub-facing docs and tooling at the root while keeping the installable skill lean:

- `skill/asking-until-100/`: installable OpenClaw skill
- `tools/`: repo-level validation and packaging tooling
- `docs/`: product contract and design notes

See `docs/product-contract.md` for the behavior contract and OpenClaw constraints that shape the
implementation.
