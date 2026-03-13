#!/usr/bin/env python3
"""
Extract a single version section from CHANGELOG.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHANGELOG_PATH = ROOT / "CHANGELOG.md"
HEADER_PATTERN = re.compile(r"^## \[(?P<version>[^\]]+)\](?: - .+)?$", re.MULTILINE)


def extract_changelog(version: str, *, changelog_path: Path = CHANGELOG_PATH) -> str:
    normalized = version.removeprefix("v")
    content = changelog_path.read_text(encoding="utf-8")
    matches = list(HEADER_PATTERN.finditer(content))

    for index, match in enumerate(matches):
        if match.group("version") != normalized:
            continue
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        section = content[start:end].strip()
        if not section:
            raise ValueError(f"CHANGELOG section for {normalized} is empty")
        return section

    raise ValueError(f"CHANGELOG section for {normalized} not found")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python tools/extract_changelog.py <version>", file=sys.stderr)
        return 1

    try:
        print(extract_changelog(sys.argv[1]))
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
