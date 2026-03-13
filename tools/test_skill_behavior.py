from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_DIR = REPO_ROOT / "skill" / "asking-until-100" / "scripts"
EXAMPLES_DIR = REPO_ROOT / "examples"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from planner import assess_prompt
from planner import load_effective_profile
from planner import load_yaml_mapping
from planner import infer_present_dimensions
from planner import infer_task_type
from planner import render_preview_text
from planner import validate_profile_data
from planner import validate_bundled_model_assumptions
import yaml
from render_project_structure import infer_template
from render_project_structure import render_structure


def _read_example(path: str) -> str:
    return (EXAMPLES_DIR / path).read_text(encoding="utf-8").strip()


def test_profile_loading_precedence_prefers_explicit_then_repo_local_then_bundled(tmp_path) -> None:
    repo_dir = tmp_path / "repo"
    repo_dir.mkdir()
    repo_profile = repo_dir / ".asking-until-100.yaml"
    repo_profile.write_text(
        _read_example("configs/repo-local-override.yaml") + "\n",
        encoding="utf-8",
    )

    resolution = load_effective_profile(
        explicit_override=EXAMPLES_DIR / "configs" / "explicit-override.yaml",
        bundled_profile="balanced",
        cwd=repo_dir,
    )

    assert resolution.sources == (
        "defaults",
        "bundled:balanced.yaml",
        "repo-local:.asking-until-100.yaml",
        "explicit:explicit-override.yaml",
    )
    assert resolution.profile["behavior"]["target_readiness"] == 90
    assert resolution.profile["behavior"]["default_rigor"] == "high"
    assert resolution.profile["behavior"]["max_initial_questions"] == 2
    assert resolution.profile["task_overrides"]["coding"]["rigor"] == "highest"
    assert resolution.profile["task_overrides"]["coding"]["required_dimensions"] == [
        "goal",
        "constraints",
        "success_criteria",
    ]


def test_mode_selection_uses_missing_dimensions_not_just_task_keywords() -> None:
    profile = load_effective_profile(bundled_profile="default-profile", cwd=REPO_ROOT).profile

    sparse = assess_prompt(
        "Scaffold a production-ready full-stack app.",
        profile,
        explicit_task_type="coding",
    )
    detailed = assess_prompt(
        (
            "Implement a backend API in this existing repo for users to export data. "
            "Target production Python 3.12, keep the current API contract, preserve "
            "maintainability, and call it done when tests pass."
        ),
        profile,
        explicit_task_type="coding",
    )

    assert sparse.mode == "report"
    assert detailed.mode == "guided"
    assert len(sparse.missing_dimensions) > len(detailed.missing_dimensions)
    assert detailed.missing_dimensions == ("product_behavior",)


def test_build_task_inference_beats_generic_debugging_cues() -> None:
    profile = load_effective_profile(bundled_profile="default-profile", cwd=REPO_ROOT).profile
    prompt = "Fix the failing CI pipeline for our existing Python service."

    result = assess_prompt(
        prompt,
        profile,
    )
    preview = render_preview_text(prompt, bundled_profile="default-profile", cwd=REPO_ROOT)

    assert result.task_type == "build"
    assert result.mode == "report"
    assert result.repo_context_applied is True
    assert result.execution_gate == "assumptions"
    assert result.structure_template == "delivery-pipeline"
    assert "repo/" in preview
    assert "service/\n  src/" not in preview


@pytest.mark.parametrize("prompt", ["failing build", "build failure", "failed build"])
def test_build_failure_noun_prompts_infer_build(prompt: str) -> None:
    profile = load_effective_profile(bundled_profile="default-profile", cwd=REPO_ROOT).profile

    result = assess_prompt(prompt, profile)

    assert result.task_type == "build"
    assert result.mode == "report"
    assert result.repo_context_applied is False
    assert result.execution_gate == "assumptions"
    assert result.structure_template == "delivery-pipeline"


@pytest.mark.parametrize("prompt", ["decision", "specific"])
def test_boundary_aware_task_inference_avoids_ci_false_positives(prompt: str) -> None:
    assert infer_task_type(prompt) == "general"
    assert "ci_provider" not in infer_present_dimensions(prompt)


def test_report_output_keeps_structure_before_required_sections() -> None:
    preview = render_preview_text(
        _read_example("prompts/coding-greenfield.txt"),
        explicit_task_type="coding",
        bundled_profile="coding-strict",
        cwd=REPO_ROOT,
    )

    ordered_markers = [
        "Provisional Project Structure",
        "Working Hypothesis",
        "Architecture Questions",
        "Product Questions",
        "Constraint Questions",
        "Decision-Critical Unknowns",
    ]
    marker_positions = [preview.index(marker) for marker in ordered_markers]

    assert marker_positions == sorted(marker_positions)
    assert "workspace/" in preview
    assert "apps/" in preview
    assert "packages/" in preview
    assert "Execution Gate: block" in preview
    assert "Repo context: not applied" in preview


def test_contract_heading_is_consistently_provisional() -> None:
    preview = render_preview_text(
        _read_example("prompts/coding-greenfield.txt"),
        explicit_task_type="coding",
        bundled_profile="coding-strict",
        cwd=REPO_ROOT,
    )
    format_reference = (
        REPO_ROOT / "skill" / "asking-until-100" / "references" / "coding-report-format.md"
    ).read_text(encoding="utf-8")
    build_golden = _read_example("golden/build-pipeline-report.txt")

    assert "Provisional Project Structure" in preview
    assert "Proposed Project Structure" not in preview
    assert "`Provisional Project Structure`" in format_reference
    assert "Proposed Project Structure" not in format_reference
    assert "Provisional Project Structure" in build_golden
    assert "Proposed Project Structure" not in build_golden


def test_project_structure_inference_covers_supported_archetypes() -> None:
    assert infer_template("Scaffold a monorepo with web and api apps.") == "monorepo"
    assert infer_template("Build a CLI for deployments.") == "cli-tool"
    assert infer_template("Create a backend API for invoices.") == "api-service"
    assert infer_template("Create a full stack dashboard.") == "full-stack"
    assert infer_template("Build a marketing site.") == "web-app"
    assert infer_template("Fix the failing CI pipeline.", task_type="build") == "delivery-pipeline"


def test_repo_dimensions_can_satisfy_existing_repo_questions() -> None:
    profile = load_effective_profile(bundled_profile="coding-strict", cwd=REPO_ROOT).profile
    fixture_root = EXAMPLES_DIR / "fixtures" / "python-service"

    result = assess_prompt(
        "Implement invoice exports in this existing repo without breaking the current API contract.",
        profile,
        explicit_task_type="coding",
        repo_root=fixture_root,
    )

    assert result.repo_context_applied is True
    assert "repo_state" in result.present_dimensions
    assert "architecture" in result.present_dimensions
    assert "interfaces" in result.present_dimensions
    assert "repo:detected" in result.repo_signals_summary
    assert "interfaces" not in result.missing_dimensions


@pytest.mark.parametrize(
    ("prompt", "expected_template"),
    [
        ("Build a marketing site.", "web-app"),
        ("Build a CLI tool.", "cli-tool"),
        ("Build a backend API for invoices.", "api-service"),
    ],
)
def test_build_creation_prompts_stay_coding(prompt: str, expected_template: str) -> None:
    profile = load_effective_profile(bundled_profile="default-profile", cwd=REPO_ROOT).profile

    result = assess_prompt(prompt, profile)

    assert infer_task_type(prompt) == "coding"
    assert result.task_type == "coding"
    assert infer_template(prompt) == expected_template


def test_render_project_structure_cli_infers_build_tree_for_raw_build_prompts() -> None:
    result = subprocess.run(
        [sys.executable, str(SCRIPT_DIR / "render_project_structure.py"), "build failure"],
        capture_output=True,
        check=True,
        text=True,
    )

    assert result.stdout.strip() == render_structure("delivery-pipeline")


def test_preview_cli_accepts_repo_root() -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT_DIR / "preview_question_report.py"),
            "Implement invoice exports in this existing repo without breaking the current API contract.",
            "--bundled-profile",
            "coding-strict",
            "--cwd",
            str(REPO_ROOT),
            "--repo-root",
            str(EXAMPLES_DIR / "fixtures" / "python-service"),
        ],
        capture_output=True,
        check=True,
        text=True,
    )

    assert "Repo context: applied" in result.stdout
    assert "Repo scan root:" in result.stdout
    assert "service/" in result.stdout


def test_unknown_bundled_profile_fails_fast() -> None:
    with pytest.raises(ValueError, match="unknown bundled profile 'missing-profile'"):
        load_effective_profile(bundled_profile="missing-profile", cwd=REPO_ROOT)

    with pytest.raises(ValueError, match="bundled profile path 'profiles/missing.yaml' does not exist"):
        load_effective_profile(bundled_profile="profiles/missing.yaml", cwd=REPO_ROOT)


def test_invalid_config_examples_fail_for_unknown_task_and_dimension() -> None:
    invalid_task = load_yaml_mapping(EXAMPLES_DIR / "configs" / "invalid-task.yaml")
    invalid_dimension = load_yaml_mapping(EXAMPLES_DIR / "configs" / "invalid-dimension.yaml")

    task_errors = validate_profile_data(
        invalid_task,
        EXAMPLES_DIR / "configs" / "invalid-task.yaml",
        allow_partial=False,
    )
    dimension_errors = validate_profile_data(
        invalid_dimension,
        EXAMPLES_DIR / "configs" / "invalid-dimension.yaml",
        allow_partial=False,
    )

    assert any("task override 'qa' is invalid" in error for error in task_errors)
    assert any("made_up_dimension" in error for error in dimension_errors)


def test_bundled_profiles_keep_pinned_model_assumptions() -> None:
    for bundled in ("default-profile", "balanced", "coding-strict", "discovery-max"):
        data = load_yaml_mapping(
            REPO_ROOT / "skill" / "asking-until-100" / "assets" / f"{bundled}.yaml"
        )
        assert validate_bundled_model_assumptions(data, bundled) == []


def test_agents_metadata_matches_repo_aware_skill_contract() -> None:
    skill_text = (REPO_ROOT / "skill" / "asking-until-100" / "SKILL.md").read_text(encoding="utf-8")
    metadata = yaml.safe_load(
        (REPO_ROOT / "skill" / "asking-until-100" / "agents" / "openai.yaml").read_text(encoding="utf-8")
    )

    interface = metadata["interface"]
    assert "Repo-aware" in skill_text or "repo-aware" in skill_text
    assert "repo-aware" in interface["short_description"].lower()
    assert "before acting" in interface["default_prompt"].lower()


def test_example_preview_golden_outputs_match() -> None:
    coding_preview = render_preview_text(
        _read_example("prompts/coding-greenfield.txt"),
        explicit_task_type="coding",
        bundled_profile="coding-strict",
        cwd=REPO_ROOT,
    )
    build_preview = render_preview_text(
        _read_example("prompts/build-pipeline.txt"),
        explicit_task_type="build",
        bundled_profile="default-profile",
        cwd=REPO_ROOT,
    )

    assert coding_preview == _read_example("golden/coding-report.txt")
    assert build_preview == _read_example("golden/build-guided.txt")
