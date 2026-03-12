from __future__ import annotations

from pathlib import Path

import yaml

from planner import choose_mode, load_effective_profile, render_preview_text
from render_project_structure import infer_template

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = ROOT / "examples"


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


def test_examples_are_parseable_yaml() -> None:
    for relative in (
        "configs/explicit-override.yaml",
        "configs/invalid-dimension.yaml",
        "configs/invalid-task.yaml",
        "configs/repo-local-override.yaml",
    ):
        assert yaml.safe_load(_read_example(relative)) is not None
