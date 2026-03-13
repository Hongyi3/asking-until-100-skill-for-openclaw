# Contributing

Thanks for contributing to `asking until 100%`.

## Workflow

1. Create a branch for your change.
2. Keep edits focused on the skill payload, examples, tests, or release tooling.
3. Run the local validation steps before opening a pull request:

```bash
pytest -q
python3 tools/validate_skill.py skill/asking-until-100
python3 tools/package_skill.py skill/asking-until-100 dist
```

## Pull request guidance

- Update tests when behavior changes.
- Update golden outputs when public preview output changes intentionally.
- Update `CHANGELOG.md` for user-visible behavior, packaging, or docs changes.
- Keep `skill/asking-until-100/SKILL.md` and `skill/asking-until-100/agents/openai.yaml` aligned.
- Keep bundled profiles pinned to the documented model assumptions.
- Use the issue forms and PR template so prompt context, repro steps, and verification evidence stay
  attached to the change.

## Scope

- Repo-level docs belong at the root or under `docs/`.
- Model-facing details belong in the installable skill directory.
- Avoid adding extra files to the packaged skill unless they directly improve agent behavior.
