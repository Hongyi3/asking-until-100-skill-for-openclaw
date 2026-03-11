#!/usr/bin/env python3
"""
Render a provisional ASCII project structure for high-rigor coding reports.
"""

from __future__ import annotations

import re
import sys

TEMPLATES = {
    "api-service": """service/
  src/
    app.py
    routes/
    domain/
    integrations/
  tests/
  pyproject.toml
  README.md""",
    "web-app": """app/
  src/
    pages/
    components/
    features/
    lib/
  public/
  tests/
  package.json""",
    "cli-tool": """tool/
  src/
    cli.py
    commands/
    core/
  tests/
  pyproject.toml
  README.md""",
    "full-stack": """project/
  apps/
    web/
    api/
  packages/
    shared/
    config/
  tests/
  package.json""",
    "monorepo": """workspace/
  apps/
    web/
    api/
    worker/
  packages/
    ui/
    config/
    shared/
  tooling/
  package.json""",
    "github-actions-pipeline": """repo/
  .github/
    workflows/
      ci.yml
      deploy.yml
  scripts/
    build.sh
    rollback.sh
  docs/
    runbooks/
      release.md
  pyproject.toml""",
    "delivery-pipeline": """repo/
  ci/
    pipeline.yml
  scripts/
    build.sh
    deploy.sh
    rollback.sh
  docs/
    runbooks/
      release.md""",
}

TERM_SEPARATOR_PATTERN = r"[\s./_-]+"


def _matches_term(prompt: str, term: str) -> bool:
    parts = re.findall(r"[a-z0-9]+", term.lower())
    if not parts:
        return False
    pattern = r"\b" + TERM_SEPARATOR_PATTERN.join(re.escape(part) for part in parts) + r"\b"
    return re.search(pattern, prompt.lower()) is not None


def _infer_build_template(prompt: str) -> str | None:
    if _matches_term(prompt, "github actions"):
        return "github-actions-pipeline"
    if any(
        _matches_term(prompt, term)
        for term in ("ci/cd", "ci", "pipeline", "release", "deploy", "deployment", "rollback")
    ):
        return "delivery-pipeline"
    return None


def infer_template(prompt: str, task_type: str | None = None) -> str | None:
    if task_type == "build":
        return _infer_build_template(prompt)

    lowered = prompt.lower()
    if "monorepo" in lowered:
        return "monorepo"
    if ("frontend" in lowered or "web" in lowered) and ("api" in lowered or "backend" in lowered):
        return "full-stack"
    if "worker" in lowered and ("web" in lowered or "api" in lowered):
        return "monorepo"
    if "cli" in lowered:
        return "cli-tool"
    if "api" in lowered or "backend" in lowered or "service" in lowered:
        return "api-service"
    if "full-stack" in lowered or "full stack" in lowered:
        return "full-stack"
    return "web-app"


def render_structure(template_name: str) -> str:
    return TEMPLATES.get(template_name, TEMPLATES["web-app"])


def main() -> int:
    if len(sys.argv) == 1:
        print(render_structure("web-app"))
        return 0

    arg = sys.argv[1]
    template_name = infer_template(arg) if arg not in TEMPLATES else arg
    print(render_structure(template_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
