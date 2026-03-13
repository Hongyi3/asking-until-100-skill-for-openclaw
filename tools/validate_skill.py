#!/usr/bin/env python3
"""
Minimal SKILL.md validator adapted from the local OpenClaw skill-creator reference.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse
from typing import Optional

try:
    import yaml
except ModuleNotFoundError:
    yaml = None

MAX_SKILL_NAME_LENGTH = 64
ALLOWED_PROPERTIES = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "user-invocable",
    "disable-model-invocation",
    "command-dispatch",
    "command-tool",
    "command-arg-mode",
    "homepage",
    "metadata",
}
ALLOWED_COMMAND_ARG_MODES = {"raw", "structured"}


def _extract_frontmatter(content: str) -> Optional[str]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return "\n".join(lines[1:index])
    return None


def _parse_simple_frontmatter(frontmatter_text: str) -> Optional[dict[str, object]]:
    parsed: dict[str, object] = {}
    current_key: Optional[str] = None
    for raw_line in frontmatter_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        is_indented = raw_line[:1].isspace()
        if is_indented:
            if current_key is None:
                return None
            current_value = parsed[current_key]
            parsed[current_key] = f"{current_value}\n{stripped}" if current_value else stripped
            continue

        if ":" not in stripped:
            return None
        key, value = stripped.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            return None
        parsed[key] = _parse_scalar_value(value)
        current_key = key
    return parsed


def _parse_scalar_value(value: str) -> object:
    if not value:
        return ""
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    if lowered == "null":
        return None
    if value.startswith("{") or value.startswith("["):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return value
    return value


def _is_valid_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def validate_skill(skill_path: str | Path) -> tuple[bool, str]:
    skill_path = Path(skill_path)
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        return False, "SKILL.md not found"

    try:
        content = skill_md.read_text(encoding="utf-8")
    except OSError as exc:
        return False, f"Could not read SKILL.md: {exc}"

    frontmatter_text = _extract_frontmatter(content)
    if frontmatter_text is None:
        return False, "Invalid frontmatter format"

    if yaml is not None:
        try:
            frontmatter = yaml.safe_load(frontmatter_text)
        except yaml.YAMLError as exc:
            return False, f"Invalid YAML in frontmatter: {exc}"
    else:
        frontmatter = _parse_simple_frontmatter(frontmatter_text)
        if frontmatter is None:
            return False, "Invalid YAML in frontmatter: unsupported syntax without PyYAML"

    if not isinstance(frontmatter, dict):
        return False, "Frontmatter must be a YAML dictionary"

    unexpected_keys = set(frontmatter.keys()) - ALLOWED_PROPERTIES
    if unexpected_keys:
        allowed = ", ".join(sorted(ALLOWED_PROPERTIES))
        unexpected = ", ".join(sorted(unexpected_keys))
        return (
            False,
            f"Unexpected key(s) in SKILL.md frontmatter: {unexpected}. Allowed properties are: {allowed}",
        )

    name = frontmatter.get("name")
    description = frontmatter.get("description")
    homepage = frontmatter.get("homepage")
    user_invocable = frontmatter.get("user-invocable")
    disable_model_invocation = frontmatter.get("disable-model-invocation")
    command_dispatch = frontmatter.get("command-dispatch")
    command_tool = frontmatter.get("command-tool")
    command_arg_mode = frontmatter.get("command-arg-mode")
    metadata = frontmatter.get("metadata")

    if not isinstance(name, str) or not name.strip():
        return False, "Missing or invalid 'name' in frontmatter"
    if not re.match(r"^[a-z0-9-]+$", name):
        return False, f"Name '{name}' should be hyphen-case"
    if name.startswith("-") or name.endswith("-") or "--" in name:
        return False, f"Name '{name}' cannot start/end with hyphen or contain consecutive hyphens"
    if len(name) > MAX_SKILL_NAME_LENGTH:
        return False, f"Name is too long ({len(name)} characters). Maximum is {MAX_SKILL_NAME_LENGTH}."

    if not isinstance(description, str) or not description.strip():
        return False, "Missing or invalid 'description' in frontmatter"
    if "<" in description or ">" in description:
        return False, "Description cannot contain angle brackets"
    if len(description) > 1024:
        return False, f"Description is too long ({len(description)} characters). Maximum is 1024."

    if homepage is not None:
        if not isinstance(homepage, str) or not homepage.strip():
            return False, "Invalid 'homepage' in frontmatter"
        if not _is_valid_url(homepage):
            return False, "Homepage must be an absolute http(s) URL"

    for key, value in (
        ("user-invocable", user_invocable),
        ("disable-model-invocation", disable_model_invocation),
        ("command-dispatch", command_dispatch),
    ):
        if value is not None and not isinstance(value, bool):
            return False, f"Invalid '{key}' in frontmatter: expected boolean"

    if command_tool is not None and (not isinstance(command_tool, str) or not command_tool.strip()):
        return False, "Invalid 'command-tool' in frontmatter"

    if command_arg_mode is not None:
        if not isinstance(command_arg_mode, str) or command_arg_mode not in ALLOWED_COMMAND_ARG_MODES:
            allowed_modes = ", ".join(sorted(ALLOWED_COMMAND_ARG_MODES))
            return False, f"Invalid 'command-arg-mode' in frontmatter: expected one of {allowed_modes}"

    if metadata is not None:
        if not isinstance(metadata, dict):
            return False, "Invalid 'metadata' in frontmatter: expected mapping/object"
        for key, value in metadata.items():
            if not isinstance(key, str) or not key.strip():
                return False, "Invalid 'metadata' in frontmatter: keys must be non-empty strings"
            if isinstance(value, (dict, list)):
                return False, "Invalid 'metadata' in frontmatter: nested objects are not supported"
        metadata_homepage = metadata.get("openclaw.homepage")
        if metadata_homepage is not None:
            if not isinstance(metadata_homepage, str) or not _is_valid_url(metadata_homepage):
                return False, "Invalid 'metadata.openclaw.homepage' in frontmatter"
        if homepage is not None and metadata_homepage is not None and metadata_homepage != homepage:
            return False, "metadata.openclaw.homepage must match homepage when both are set"

    return True, "Skill is valid!"


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python tools/validate_skill.py <skill_directory>")
        return 1

    valid, message = validate_skill(sys.argv[1])
    print(message)
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
