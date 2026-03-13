from __future__ import annotations

from pathlib import Path

import yaml

from planner import choose_mode, load_effective_profile, render_preview_text
from render_project_structure import infer_template, inspect_repo

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = ROOT / "examples"
FIXTURES_DIR = EXAMPLES_DIR / "fixtures"


def _read_example(relative_path: str) -> str:
    return (EXAMPLES_DIR / relative_path).read_text(encoding="utf-8").strip()


def test_profile_discovery_precedence(tmp_path: Path) -> None:
    repo_root = tmp_path
    (repo_root / ".asking-until-100.yaml").write_text(
        _read_example("configs/repo-local-override.yaml"),
        encoding="utf-8",
    )

    resolution = load_effective_profile(
        explicit_override=EXAMPLES_DIR / "configs" / "explicit-override.yaml",
        bundled_profile="balanced",
        cwd=repo_root,
    )

    assert resolution.sources == (
        "defaults",
        "bundled:balanced.yaml",
        "repo-local:.asking-until-100.yaml",
        "explicit:explicit-override.yaml",
    )
    profile = resolution.profile
    assert profile["behavior"]["target_readiness"] == 90
    assert profile["behavior"]["default_rigor"] == "high"
    assert profile["behavior"]["max_initial_questions"] == 2
    assert profile["task_overrides"]["coding"]["rigor"] == "highest"
    assert profile["task_overrides"]["coding"]["required_dimensions"] == [
        "goal",
        "constraints",
        "success_criteria",
    ]


def test_mode_selection_uses_missing_dimensions_and_rigor() -> None:
    assert (
        choose_mode(
            task_type="coding",
            rigor="highest",
            report_trigger=True,
            report_for_high_rigor_coding=True,
            readiness=50,
            target_readiness=100,
            required_dimensions=("goal", "repo_state", "constraints", "success_criteria"),
            missing_dimensions=("repo_state", "constraints"),
        )
        == "report"
    )
    assert (
        choose_mode(
            task_type="architecture",
            rigor="high",
            report_trigger=True,
            report_for_high_rigor_coding=True,
            readiness=33,
            target_readiness=90,
            required_dimensions=("goal", "dependencies", "constraints", "tradeoffs"),
            missing_dimensions=("goal", "dependencies", "constraints", "tradeoffs"),
        )
        == "deep"
    )
    assert (
        choose_mode(
            task_type="general",
            rigor="low",
            report_trigger=False,
            report_for_high_rigor_coding=True,
            readiness=100,
            target_readiness=80,
            required_dimensions=("goal",),
            missing_dimensions=(),
        )
        == "fast"
    )


def test_asking_intensity_override_derives_behavior_defaults() -> None:
    resolution = load_effective_profile(
        explicit_override=EXAMPLES_DIR / "configs" / "intensity-only.yaml",
        bundled_profile="balanced",
        cwd=ROOT,
    )

    behavior = resolution.profile["behavior"]
    assert behavior["asking_intensity"] == 25
    assert behavior["target_readiness"] == 85
    assert behavior["max_initial_questions"] == 3
    assert behavior["max_follow_up_questions"] == 1


def test_explicit_behavior_values_win_over_asking_intensity_mapping() -> None:
    resolution = load_effective_profile(
        explicit_override=EXAMPLES_DIR / "configs" / "intensity-with-explicit.yaml",
        bundled_profile="default-profile",
        cwd=ROOT,
    )

    behavior = resolution.profile["behavior"]
    assert behavior["asking_intensity"] == 75
    assert behavior["target_readiness"] == 92
    assert behavior["max_initial_questions"] == 3
    assert behavior["max_follow_up_questions"] == 4


def test_coding_preview_matches_golden_output() -> None:
    prompt = _read_example("prompts/coding-greenfield.txt").strip()
    actual = render_preview_text(
        prompt,
        bundled_profile="coding-strict",
        cwd=ROOT,
    )
    expected = _read_example("golden/coding-greenfield-report.txt")
    assert actual == expected.rstrip("\n")


def test_build_preview_matches_golden_output() -> None:
    prompt = _read_example("prompts/build-pipeline.txt").strip()
    actual = render_preview_text(
        prompt,
        bundled_profile="discovery-max",
        cwd=ROOT,
    )
    expected = _read_example("golden/build-pipeline-report.txt")
    assert actual == expected.rstrip("\n")


def test_report_sections_are_ordered_and_include_structure() -> None:
    prompt = _read_example("prompts/coding-greenfield.txt").strip()
    actual = render_preview_text(prompt, bundled_profile="coding-strict", cwd=ROOT)

    headings = [
        "Provisional Project Structure",
        "Working Hypothesis",
        "Architecture Questions",
        "Product Questions",
        "Constraint Questions",
        "Decision-Critical Unknowns",
    ]
    positions = [actual.index(heading) for heading in headings]
    assert positions == sorted(positions)
    assert "workspace/" in actual
    assert "Execution Gate: block" in actual
    assert "Repo context: not applied" in actual
    assert "Repo signals summary:" not in actual


def test_generic_build_report_keeps_structure_before_working_hypothesis() -> None:
    actual = render_preview_text("build failure", bundled_profile="discovery-max", cwd=ROOT)

    headings = [
        "Provisional Project Structure",
        "Working Hypothesis",
        "Architecture Questions",
        "Product Questions",
        "Constraint Questions",
        "Decision-Critical Unknowns",
    ]
    positions = [actual.index(heading) for heading in headings]

    assert positions == sorted(positions)
    assert "repo/" in actual
    assert "ci/" in actual
    assert "pyproject.toml" not in actual
    assert "Execution Gate: block" in actual
    assert "Repo context: not applied" in actual
    assert "Repo scan root:" not in actual


def test_structure_inference_prefers_monorepo_for_multi_app_prompt() -> None:
    prompt = _read_example("prompts/coding-greenfield.txt").strip()
    assert infer_template(prompt) == "monorepo"


def test_non_report_preview_uses_section_specific_questions() -> None:
    actual = render_preview_text(
        "Investigate the current auth workflow in this repo before changing anything.",
        explicit_task_type="discovery",
        bundled_profile="balanced",
        cwd=ROOT,
    )
    assert "Recommended Questions" not in actual
    assert "Constraint Questions" in actual
    assert "Decision-Critical Unknowns" in actual
    assert "Execution Gate: assumptions" in actual
    assert "Repo context: applied" in actual


def test_repo_inspection_detects_fixture_shapes_and_signals() -> None:
    monorepo = inspect_repo(FIXTURES_DIR / "monorepo", max_depth=2)
    frontend = inspect_repo(FIXTURES_DIR / "frontend-app", max_depth=2)
    build_repo = inspect_repo(FIXTURES_DIR / "ci-pipeline", max_depth=2)
    mixed = inspect_repo(FIXTURES_DIR / "mixed-manifests", max_depth=2)

    assert monorepo.archetype_hint == "monorepo"
    assert "node" in monorepo.runtime_signals
    assert "pnpm" in monorepo.package_manager_signals
    assert "workspace" in monorepo.environment_signals
    assert frontend.archetype_hint == "web-app"
    assert "npm" in frontend.package_manager_signals
    assert "node:>=20" in frontend.environment_signals
    assert "ui" in frontend.interface_signals
    assert "github-actions" in build_repo.ci_signals
    assert "fly.io" in build_repo.deploy_signals
    assert "container" in build_repo.environment_signals
    assert "production" in build_repo.environment_signals
    assert "python" in mixed.runtime_signals
    assert "pnpm" in mixed.package_manager_signals
    assert "workspace" in mixed.environment_signals


def test_repo_aware_coding_preview_uses_explicit_repo_root_structure() -> None:
    actual = render_preview_text(
        _read_example("prompts/coding-existing-repo.txt"),
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "python-service",
    )

    assert actual == _read_example("golden/coding-existing-repo-report.txt")
    assert "Which API, data, or UI contracts are already committed?" not in actual


def test_greenfield_preview_ignores_unrelated_cwd_repo_signals() -> None:
    actual = render_preview_text(
        _read_example("prompts/coding-greenfield.txt"),
        bundled_profile="coding-strict",
        cwd=ROOT,
    )

    assert "Repo context: not applied" in actual
    assert "Repo scan root:" not in actual
    assert "Repo signals:" not in actual


def test_explicit_repo_root_forces_repo_context_even_without_prompt_overlap() -> None:
    actual = render_preview_text(
        "Implement invoice exports without breaking the current API contract.",
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "python-service",
    )

    assert "Repo context: applied" in actual
    assert "Repo scan root:" in actual
    assert "shape:api-service" in actual


def test_examples_are_parseable_yaml() -> None:
    for relative in (
        "configs/explicit-override.yaml",
        "configs/intensity-only.yaml",
        "configs/intensity-with-explicit.yaml",
        "configs/invalid-dimension.yaml",
        "configs/invalid-execution-gate.yaml",
        "configs/invalid-report-basis.yaml",
        "configs/invalid-task.yaml",
        "configs/repo-local-override.yaml",
    ):
        assert yaml.safe_load(_read_example(relative)) is not None
