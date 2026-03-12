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
BUILD_CONTEXT_TERMS = (
    "github actions",
    "ci/cd",
    "ci",
    "cd",
    "pipeline",
    "build pipeline",
    "build system",
    "build tooling",
    "build output",
    "build logs",
    "rollback",
)
BUILD_CREATION_PATTERN = re.compile(
    r"\bbuild(?:\s+(?:a|an|the|my|our|new|another))?\s+"
    r"(?:marketing\s+site|landing\s+page|website|site|app|dashboard|frontend|backend|"
    r"api|service|worker|cli(?:\s+tool)?|tool|library|package|sdk)\b"
)
BUILD_FAILURE_PATTERNS = (
    re.compile(r"\bfailing(?:\s+\w+){0,2}\s+builds?\b"),
    re.compile(r"\bfailed(?:\s+\w+){0,2}\s+builds?\b"),
    re.compile(r"\bbroken(?:\s+\w+){0,2}\s+builds?\b"),
    re.compile(r"\bbuild(?:\s+\w+){0,2}\s+failure(?:s)?\b"),
)


def _matches_term(prompt: str, term: str) -> bool:
    parts = re.findall(r"[a-z0-9]+", term.lower())
    if not parts:
        return False
    pattern = r"\b" + TERM_SEPARATOR_PATTERN.join(re.escape(part) for part in parts) + r"\b"
    return re.search(pattern, prompt.lower()) is not None


def _looks_like_build_creation_prompt(prompt: str) -> bool:
    return BUILD_CREATION_PATTERN.search(prompt.lower()) is not None


def _matches_build_failure(prompt: str) -> bool:
    lowered = prompt.lower()
    return any(pattern.search(lowered) is not None for pattern in BUILD_FAILURE_PATTERNS)


def is_build_task_prompt(prompt: str) -> bool:
    lowered = prompt.lower()
    if _looks_like_build_creation_prompt(lowered):
        return False
    if _matches_build_failure(lowered):
        return True
    return any(_matches_term(lowered, term) for term in BUILD_CONTEXT_TERMS)


def _infer_build_template(prompt: str) -> str:
    if _matches_term(prompt, "github actions"):
        return "github-actions-pipeline"
    return "delivery-pipeline"


def infer_template(prompt: str, task_type: str | None = None) -> str | None:
    if task_type == "build" or (task_type is None and is_build_task_prompt(prompt)):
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
