from __future__ import annotations

from pathlib import Path

from validate_skill import validate_skill


def _write_skill(tmp_path: Path, frontmatter: str) -> Path:
    skill_dir = tmp_path / "sample-skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text(
        f"{frontmatter}\n\n# Sample Skill\n",
        encoding="utf-8",
    )
    return skill_dir


def test_validator_accepts_official_openclaw_frontmatter_fields(tmp_path: Path) -> None:
    skill_dir = _write_skill(
        tmp_path,
        """---
name: sample-skill
description: Example skill for validator coverage.
homepage: https://github.com/example/sample-skill
user-invocable: true
metadata: {"openclaw.skillKey":"sample-skill","openclaw.summary":"Example summary","openclaw.homepage":"https://github.com/example/sample-skill"}
---""",
    )

    valid, message = validate_skill(skill_dir)

    assert valid is True
    assert message == "Skill is valid!"


def test_validator_rejects_unknown_frontmatter_keys(tmp_path: Path) -> None:
    skill_dir = _write_skill(
        tmp_path,
        """---
name: sample-skill
description: Example skill for validator coverage.
favorite-color: blue
---""",
    )

    valid, message = validate_skill(skill_dir)

    assert valid is False
    assert "Unexpected key(s)" in message
    assert "favorite-color" in message


def test_validator_requires_boolean_user_invocable(tmp_path: Path) -> None:
    skill_dir = _write_skill(
        tmp_path,
        """---
name: sample-skill
description: Example skill for validator coverage.
user-invocable: "yes"
---""",
    )

    valid, message = validate_skill(skill_dir)

    assert valid is False
    assert "user-invocable" in message


def test_validator_requires_metadata_object_and_matching_homepage(tmp_path: Path) -> None:
    skill_dir = _write_skill(
        tmp_path,
        """---
name: sample-skill
description: Example skill for validator coverage.
homepage: https://github.com/example/sample-skill
metadata: {"openclaw.homepage":"https://docs.example.com/sample-skill"}
---""",
    )

    valid, message = validate_skill(skill_dir)

    assert valid is False
    assert "metadata.openclaw.homepage must match homepage" in message
