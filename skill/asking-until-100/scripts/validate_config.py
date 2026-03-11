#!/usr/bin/env python3
"""
Validate asking-until-100 profile files.
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

ALLOWED_RIGOR = {"low", "medium", "high", "highest"}
REQUIRED_TOP_KEYS = {"version", "model_assumptions", "behavior", "task_overrides"}
REQUIRED_BEHAVIOR_KEYS = {
    "target_readiness",
    "default_rigor",
    "max_initial_questions",
    "max_follow_up_questions",
    "include_answer_options",
    "thought_provoking_ratio",
    "report_for_high_rigor_coding",
}


def _error(path: Path, message: str) -> str:
    return f"{path}: {message}"


def validate_profile(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except OSError as exc:
        return [_error(path, f"could not read file: {exc}")]
    except yaml.YAMLError as exc:
        return [_error(path, f"invalid YAML: {exc}")]

    if not isinstance(data, dict):
        return [_error(path, "top-level content must be a mapping")]

    missing_top = REQUIRED_TOP_KEYS - set(data.keys())
    if missing_top:
        errors.append(_error(path, f"missing top-level keys: {', '.join(sorted(missing_top))}"))

    behavior = data.get("behavior")
    if not isinstance(behavior, dict):
        errors.append(_error(path, "behavior must be a mapping"))
    else:
        missing_behavior = REQUIRED_BEHAVIOR_KEYS - set(behavior.keys())
        if missing_behavior:
            errors.append(
                _error(path, f"missing behavior keys: {', '.join(sorted(missing_behavior))}")
            )
        rigor = behavior.get("default_rigor")
        if rigor not in ALLOWED_RIGOR:
            errors.append(_error(path, f"default_rigor must be one of {sorted(ALLOWED_RIGOR)}"))
        readiness = behavior.get("target_readiness")
        if not isinstance(readiness, int) or not 0 <= readiness <= 100:
            errors.append(_error(path, "target_readiness must be an integer between 0 and 100"))
        for key in ("max_initial_questions", "max_follow_up_questions"):
            value = behavior.get(key)
            if not isinstance(value, int) or value < 0:
                errors.append(_error(path, f"{key} must be a non-negative integer"))
        ratio = behavior.get("thought_provoking_ratio")
        if not isinstance(ratio, (int, float)) or not 0.0 <= float(ratio) <= 1.0:
            errors.append(_error(path, "thought_provoking_ratio must be between 0.0 and 1.0"))
        for key in ("include_answer_options", "report_for_high_rigor_coding"):
            value = behavior.get(key)
            if not isinstance(value, bool):
                errors.append(_error(path, f"{key} must be a boolean"))

    model_assumptions = data.get("model_assumptions")
    if not isinstance(model_assumptions, dict):
        errors.append(_error(path, "model_assumptions must be a mapping"))
    else:
        for key in ("family", "reasoning_effort"):
            value = model_assumptions.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(_error(path, f"model_assumptions.{key} must be a non-empty string"))

    task_overrides = data.get("task_overrides")
    if not isinstance(task_overrides, dict) or not task_overrides:
        errors.append(_error(path, "task_overrides must be a non-empty mapping"))
    else:
        for task_name, override in task_overrides.items():
            if not isinstance(override, dict):
                errors.append(_error(path, f"task override '{task_name}' must be a mapping"))
                continue
            rigor = override.get("rigor")
            if rigor not in ALLOWED_RIGOR:
                errors.append(
                    _error(path, f"task override '{task_name}' has invalid rigor '{rigor}'")
                )
            report_trigger = override.get("report_trigger")
            if not isinstance(report_trigger, bool):
                errors.append(
                    _error(path, f"task override '{task_name}' report_trigger must be boolean")
                )
            required_dimensions = override.get("required_dimensions")
            if not isinstance(required_dimensions, list) or not required_dimensions:
                errors.append(
                    _error(path, f"task override '{task_name}' requires a non-empty dimension list")
                )
            elif not all(isinstance(item, str) and item.strip() for item in required_dimensions):
                errors.append(
                    _error(path, f"task override '{task_name}' dimensions must be non-empty strings")
                )

    return errors


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python validate_config.py <config.yaml> [<config.yaml> ...]")
        return 1

    errors: list[str] = []
    for raw_path in sys.argv[1:]:
        errors.extend(validate_profile(Path(raw_path)))

    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1

    print("All config profiles are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
