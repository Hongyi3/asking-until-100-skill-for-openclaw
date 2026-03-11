#!/usr/bin/env python3
"""
Show the effective profile after merging the default profile with an override.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml


def deep_merge(base: dict, override: dict) -> dict:
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_yaml(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Explain profile merging.")
    parser.add_argument(
        "--base",
        default=str(Path(__file__).resolve().parents[1] / "assets" / "default-profile.yaml"),
        help="Base profile path",
    )
    parser.add_argument("--override", required=True, help="Override profile path")
    args = parser.parse_args()

    merged = deep_merge(load_yaml(Path(args.base)), load_yaml(Path(args.override)))
    print(yaml.safe_dump(merged, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
