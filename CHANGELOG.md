# Changelog

All notable changes to this project will be documented in this file.

The format is inspired by Keep a Changelog and uses semver release headings so GitHub Releases and
ClawHub publishes can pull version-specific notes from a single source of truth.

## [Unreleased]

### Added

- ClawHub-first install and publish guidance.
- OpenClaw frontmatter metadata for homepage and slash-command discovery.
- Repo-aware eval coverage for eight public scenarios.
- Community contribution templates and release documentation.

### Changed

- Repo-aware inference now parses manifest, workflow, and deploy file contents to suppress more
  repo-known questions.
- Constraint questions are ordered by decision risk within each report section.

## [1.0.0] - 2026-03-13

### Added

- Initial public release of `asking-until-100`.
- Readiness-driven questioning for coding, build, architecture, debugging, discovery, and general
  tasks.
- Repo-aware project structure rendering, preview tooling, validation, tests, and packaged release
  artifacts.
