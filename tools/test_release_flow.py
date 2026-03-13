from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

import yaml

from extract_changelog import extract_changelog
from package_skill import package_skill


REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skill" / "asking-until-100"
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"


def test_package_skill_smoke_test(tmp_path: Path) -> None:
    temp_skill_dir = tmp_path / "asking-until-100"
    shutil.copytree(SKILL_DIR, temp_skill_dir)
    (temp_skill_dir / ".DS_Store").write_text("junk", encoding="utf-8")
    (temp_skill_dir / "assets" / "Thumbs.db").write_text("junk", encoding="utf-8")

    package_path = package_skill(temp_skill_dir, tmp_path)

    assert package_path is not None
    assert package_path.exists()

    with zipfile.ZipFile(package_path) as archive:
        names = set(archive.namelist())

    assert "asking-until-100/SKILL.md" in names
    assert "asking-until-100/agents/openai.yaml" in names
    assert "asking-until-100/assets/default-profile.yaml" in names
    assert "asking-until-100/references/protocol.md" in names
    assert all(not name.endswith(".DS_Store") for name in names)
    assert all("Thumbs.db" not in name for name in names)


def test_release_workflow_has_tag_and_manual_triggers_and_expected_assets() -> None:
    workflow = yaml.safe_load((WORKFLOWS_DIR / "release.yml").read_text(encoding="utf-8"))
    steps = workflow["jobs"]["release"]["steps"]
    step_text = "\n".join(str(step) for step in steps)

    assert workflow["name"] == "release"
    assert workflow["on"]["push"]["tags"] == ["v*"]
    assert "workflow_dispatch" in workflow["on"]
    assert "asking-until-100.skill" in step_text
    assert "sha256" in step_text
    assert "action-gh-release" in step_text
    assert "extract_changelog.py" in step_text


def test_clawhub_publish_workflow_uses_manual_dispatch_and_changelog() -> None:
    workflow = yaml.safe_load((WORKFLOWS_DIR / "clawhub-publish.yml").read_text(encoding="utf-8"))
    steps = workflow["jobs"]["publish"]["steps"]
    step_text = "\n".join(str(step) for step in steps)

    assert workflow["name"] == "clawhub-publish"
    assert "workflow_dispatch" in workflow["on"]
    assert "CLAWHUB_TOKEN" in step_text
    assert "clawhub publish" in step_text
    assert "extract_changelog.py" in step_text
    assert "--tags latest" in step_text


def test_validate_workflow_still_covers_validation_and_tests() -> None:
    workflow = yaml.safe_load((WORKFLOWS_DIR / "validate.yml").read_text(encoding="utf-8"))
    steps = workflow["jobs"]["validate"]["steps"]
    step_text = "\n".join(str(step) for step in steps)

    assert "validate_skill.py" in step_text
    assert "validate_config.py" in step_text
    assert "pytest" in step_text
    assert "package_skill.py" in step_text


def test_extract_changelog_returns_version_notes() -> None:
    notes = extract_changelog("1.0.0")

    assert "Initial public release" in notes
    assert "Readiness-driven questioning" in notes


def test_repo_contains_public_release_metadata() -> None:
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    assert (REPO_ROOT / "LICENSE").exists()
    assert (REPO_ROOT / "CONTRIBUTING.md").exists()
    assert (REPO_ROOT / "SECURITY.md").exists()
    assert (REPO_ROOT / "CHANGELOG.md").exists()
    assert (REPO_ROOT / "CODE_OF_CONDUCT.md").exists()
    assert (REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "bug-report.yml").exists()
    assert (REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "question-quality.yml").exists()
    assert (REPO_ROOT / ".github" / "ISSUE_TEMPLATE" / "feature-request.yml").exists()
    assert (REPO_ROOT / ".github" / "PULL_REQUEST_TEMPLATE.md").exists()
    assert "clawhub install asking-until-100" in readme
    assert "asking-until-100.skill" in readme
    assert "asking-until-100.skill.sha256" in readme
