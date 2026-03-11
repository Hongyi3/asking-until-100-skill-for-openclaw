#!/usr/bin/env python3
"""
Render a provisional ASCII project structure for high-rigor coding reports.
"""

from __future__ import annotations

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
}


def infer_template(prompt: str) -> str:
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
