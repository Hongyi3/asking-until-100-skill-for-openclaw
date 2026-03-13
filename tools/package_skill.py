#!/usr/bin/env python3
"""
Minimal skill packager adapted from the local OpenClaw skill-creator reference.
"""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path

from validate_skill import validate_skill

EXCLUDED_DIRS = {".git", ".svn", ".hg", "__pycache__", "node_modules"}
EXCLUDED_FILE_NAMES = {".DS_Store", "Thumbs.db", "Desktop.ini"}


def _should_exclude(_path: Path, rel_parts: tuple[str, ...]) -> bool:
    if any(part in EXCLUDED_DIRS for part in rel_parts):
        return True
    if any(part in EXCLUDED_FILE_NAMES for part in rel_parts):
        return True
    return any(part.startswith("._") for part in rel_parts)


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def package_skill(skill_path: str | Path, output_dir: str | Path | None = None) -> Path | None:
    skill_path = Path(skill_path).resolve()
    if not skill_path.exists() or not skill_path.is_dir():
        print(f"[ERROR] Skill folder not found: {skill_path}")
        return None

    valid, message = validate_skill(skill_path)
    if not valid:
        print(f"[ERROR] Validation failed: {message}")
        return None

    output_path = Path(output_dir).resolve() if output_dir else Path.cwd()
    output_path.mkdir(parents=True, exist_ok=True)
    skill_filename = output_path / f"{skill_path.name}.skill"

    with zipfile.ZipFile(skill_filename, "w", zipfile.ZIP_DEFLATED) as zipf:
        for file_path in skill_path.rglob("*"):
            if file_path.is_symlink():
                continue
            rel_parts = file_path.relative_to(skill_path).parts
            if _should_exclude(file_path, rel_parts):
                continue
            if not file_path.is_file():
                continue

            resolved_file = file_path.resolve()
            if not _is_within(resolved_file, skill_path):
                print(f"[ERROR] File escapes skill root: {file_path}")
                return None

            if resolved_file == skill_filename.resolve():
                continue

            arcname = Path(skill_path.name) / file_path.relative_to(skill_path)
            zipf.write(file_path, arcname)

    print(f"[OK] Packaged skill to: {skill_filename}")
    return skill_filename


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python tools/package_skill.py <path/to/skill-folder> [output-directory]")
        return 1

    skill_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    result = package_skill(skill_path, output_dir)
    return 0 if result else 1


if __name__ == "__main__":
    raise SystemExit(main())
