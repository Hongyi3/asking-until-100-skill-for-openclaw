#!/usr/bin/env python3
"""
Preview the questioning mode and a skeleton report for a prompt.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from render_project_structure import infer_template, render_structure

TASK_KEYWORDS = {
    "build": ("build", "deploy", "ci", "pipeline", "package", "release"),
    "coding": ("build me", "implement", "scaffold", "app", "service", "api", "frontend", "backend"),
    "architecture": ("architecture", "design", "system", "tradeoff", "boundary"),
}


def load_profile(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def infer_task_type(prompt: str) -> str:
    lowered = prompt.lower()
    for task_type, keywords in TASK_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return task_type
    return "general"


def choose_mode(task_type: str, prompt: str, profile: dict) -> str:
    override = profile.get("task_overrides", {}).get(task_type, {})
    rigor = override.get("rigor", profile.get("behavior", {}).get("default_rigor", "medium"))
    lowered = prompt.lower()
    if override.get("report_trigger") and (
        rigor in {"high", "highest"}
        or any(word in lowered for word in ("greenfield", "production", "architecture", "scaffold"))
    ):
        return "report"
    if rigor in {"high", "highest"}:
        return "deep"
    if rigor == "medium":
        return "guided"
    return "fast"


def build_question_stub(title: str, hypothesis: str, options: list[str]) -> str:
    option_lines = "\n".join(f"  - {option}" for option in options)
    return (
        f"- {title}\n"
        f"  Why this matters: this answer changes the implementation path.\n"
        f"  Working hypothesis: {hypothesis}\n"
        f"  Suggested answers:\n{option_lines}\n"
        f"  Free-form: provide your own answer if none of the options fit.\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview the asking-until-100 report format.")
    parser.add_argument("prompt", help="Prompt to analyze")
    parser.add_argument(
        "--profile",
        default=str(Path(__file__).resolve().parents[1] / "assets" / "default-profile.yaml"),
        help="Path to a profile yaml file",
    )
    args = parser.parse_args()

    profile = load_profile(Path(args.profile))
    task_type = infer_task_type(args.prompt)
    mode = choose_mode(task_type, args.prompt, profile)

    print(f"Task type: {task_type}")
    print(f"Mode: {mode}")

    if mode == "report" and task_type in {"coding", "build", "architecture"}:
        template_name = infer_template(args.prompt)
        print("\nProposed Project Structure")
        print(render_structure(template_name))

    print("\nWorking Hypothesis")
    print("- The request is missing a few implementation-shaping decisions.")

    print("\nQuestions")
    print(
        build_question_stub(
            "What shape should the solution take?",
            "A conventional structure will be good enough unless there is a deployment or team constraint.",
            ["single app", "api plus frontend", "monorepo", "other"],
        )
    )
    print(
        build_question_stub(
            "What is the most important constraint?",
            "Performance, delivery speed, and maintainability are the likely competing priorities.",
            ["ship quickly", "maximize maintainability", "optimize performance", "fit existing stack"],
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
