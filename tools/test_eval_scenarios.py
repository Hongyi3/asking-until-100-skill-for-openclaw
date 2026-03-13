from __future__ import annotations

from pathlib import Path

from planner import load_effective_profile, render_preview_text


ROOT = Path(__file__).resolve().parents[1]
FIXTURES_DIR = ROOT / "examples" / "fixtures"
PROMPTS_DIR = ROOT / "examples" / "prompts"


def _read_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8").strip()


def _ordered_headings(preview: str) -> None:
    headings = [
        "Provisional Project Structure",
        "Working Hypothesis",
        "Architecture Questions",
        "Product Questions",
        "Constraint Questions",
        "Decision-Critical Unknowns",
    ]
    positions = [preview.index(heading) for heading in headings]
    assert positions == sorted(positions)


def test_eval_greenfield_coding_report_stays_repo_independent() -> None:
    preview = render_preview_text(
        _read_prompt("coding-greenfield.txt"),
        bundled_profile="coding-strict",
        cwd=ROOT,
    )

    _ordered_headings(preview)
    assert "Task type: coding" in preview
    assert "Mode: report" in preview
    assert "Execution Gate: block" in preview
    assert "Repo context: not applied" in preview
    assert "Repo scan root:" not in preview


def test_eval_existing_python_service_suppresses_repo_known_questions() -> None:
    preview = render_preview_text(
        _read_prompt("coding-existing-repo.txt"),
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "python-service",
    )

    _ordered_headings(preview)
    assert "Repo context: applied" in preview
    assert "runtime:python" in preview
    assert "package-manager:poetry" in preview
    assert "environment:python:>=3.11" in preview
    assert "interfaces:http-api" in preview
    assert "Which environment constraints should I assume?" not in preview
    assert "Which API, data, or UI contracts are already committed?" not in preview


def test_eval_frontend_app_suppresses_runtime_and_interface_questions() -> None:
    preview = render_preview_text(
        "Implement a settings page in this existing frontend app without changing routing conventions.",
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "frontend-app",
    )

    _ordered_headings(preview)
    assert "Repo context: applied" in preview
    assert "shape:web-app" in preview
    assert "package-manager:npm" in preview
    assert "interfaces:ui" in preview
    assert "Which runtime and version should I target?" not in preview
    assert "Which API, data, or UI contracts are already committed?" not in preview


def test_eval_monorepo_architecture_preserves_workspace_signals() -> None:
    preview = render_preview_text(
        "Design the rollout plan for a new billing domain in this existing monorepo without changing workspace boundaries.",
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "monorepo",
    )

    assert "Task type: architecture" in preview
    assert "Repo context: applied" in preview
    assert "shape:monorepo" in preview
    assert "package-manager:pnpm" in preview
    assert "environment:workspace" in preview
    assert "Which package manager or build tool is authoritative?" not in preview


def test_eval_generic_build_failure_keeps_repo_unknowns_open() -> None:
    preview = render_preview_text(
        "build failure",
        bundled_profile="discovery-max",
        cwd=ROOT,
    )

    _ordered_headings(preview)
    assert "Task type: build" in preview
    assert "Repo context: not applied" in preview
    assert "Which CI provider owns the canonical workflow?" in preview
    assert "Which package manager and lockfile should the build trust?" in preview


def test_eval_github_actions_pipeline_uses_repo_signals_to_trim_questions() -> None:
    preview = render_preview_text(
        _read_prompt("build-pipeline.txt"),
        bundled_profile="discovery-max",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "ci-pipeline",
    )

    _ordered_headings(preview)
    assert "Repo context: applied" in preview
    assert "ci:github-actions" in preview
    assert "deploy:docker, fly.io" in preview
    assert "environment:ci-runner, container, production, python:>=3.11" in preview
    assert "Which CI provider owns the canonical workflow?" not in preview
    assert "What artifact or deployment target is the build trying to satisfy?" not in preview
    assert "Which failing output should I use as the anchor for the build plan?" not in preview


def test_eval_mixed_manifests_discovery_reports_combined_tooling_signals() -> None:
    preview = render_preview_text(
        "Audit the current tooling setup in this repo before changing anything.",
        bundled_profile="balanced",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "mixed-manifests",
        explicit_task_type="discovery",
    )

    assert "Task type: discovery" in preview
    assert "Repo context: applied" in preview
    assert "runtime:node, python" in preview
    assert "package-manager:pnpm" in preview
    assert "environment:workspace" in preview


def test_eval_explicit_repo_root_forces_repo_context_on_sparse_prompt() -> None:
    profile = load_effective_profile(bundled_profile="coding-strict", cwd=ROOT).profile
    preview = render_preview_text(
        "Implement invoice exports without breaking the current API contract.",
        bundled_profile="coding-strict",
        cwd=ROOT,
        repo_root=FIXTURES_DIR / "python-service",
    )

    assert profile["behavior"]["report_basis"] == "repo_plus_prompt"
    assert "Repo context: applied" in preview
    assert "Repo scan root:" in preview
    assert "shape:api-service" in preview
