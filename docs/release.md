# Release Guide

## Versioning

- Use semver tags in the form `vMAJOR.MINOR.PATCH`.
- Keep `CHANGELOG.md` as the release-note source of truth.
- Add user-visible changes to `## [Unreleased]` while work is in progress.
- Before cutting a release, move the relevant notes into the target version heading.

## Local Validation

```bash
pytest -q
python3 tools/validate_skill.py skill/asking-until-100
python3 tools/package_skill.py skill/asking-until-100 dist
sha256sum dist/asking-until-100.skill
```

## GitHub Release

1. Ensure `CHANGELOG.md` contains a section for the target version, for example `## [1.0.1]`.
2. Commit the release prep.
3. Create and push the tag:

```bash
git tag v1.0.1
git push origin v1.0.1
```

The release workflow packages `asking-until-100.skill`, writes
`asking-until-100.skill.sha256`, and publishes the assets to GitHub Releases.

## ClawHub Publish

The repo includes a manual GitHub Actions workflow for ClawHub publishing. It:

- installs the `clawhub` CLI
- extracts the requested version notes from `CHANGELOG.md`
- logs in with `CLAWHUB_TOKEN`
- publishes `skill/asking-until-100` with the `latest` tag

Manual fallback:

```bash
npm i -g clawhub
clawhub login --token "$CLAWHUB_TOKEN" --no-browser
clawhub publish skill/asking-until-100 \
  --slug asking-until-100 \
  --name "Asking Until 100" \
  --version 1.0.1 \
  --tags latest \
  --changelog "$(python3 tools/extract_changelog.py 1.0.1)" \
  --no-input
```

If you do not want to use the helper script, paste the matching changelog section text directly into
`--changelog`.

## Post-Release Checklist

- Verify the GitHub Release contains `.skill` and `.sha256`.
- Install the new version from ClawHub in a clean workspace.
- Spot-check that the skill appears as a user-invocable skill in OpenClaw.
- Link the benchmark or eval highlights in the release notes when the change affects question
  quality or repo-awareness.
