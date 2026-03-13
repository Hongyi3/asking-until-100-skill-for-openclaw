from __future__ import annotations

from pathlib import Path

from validate_config import validate_profile

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = ROOT / "examples"


def test_partial_repo_override_is_allowed_when_requested() -> None:
    errors = validate_profile(
        EXAMPLES_DIR / "configs" / "repo-local-override.yaml",
        allow_partial=True,
    )
    assert errors == []


def test_invalid_task_name_fails_validation() -> None:
    errors = validate_profile(EXAMPLES_DIR / "configs" / "invalid-task.yaml")
    assert any("task override 'qa'" in error and "allowed task types" in error for error in errors)


def test_invalid_dimension_name_fails_validation() -> None:
    errors = validate_profile(EXAMPLES_DIR / "configs" / "invalid-dimension.yaml")
    assert any("uses invalid dimension" in error for error in errors)


def test_invalid_execution_gate_fails_validation() -> None:
    errors = validate_profile(
        EXAMPLES_DIR / "configs" / "invalid-execution-gate.yaml",
        allow_partial=True,
    )
    assert any("execution_gate must be one of" in error for error in errors)


def test_invalid_report_basis_fails_validation() -> None:
    errors = validate_profile(
        EXAMPLES_DIR / "configs" / "invalid-report-basis.yaml",
        allow_partial=True,
    )
    assert any("report_basis must be one of" in error for error in errors)


def test_malformed_yaml_is_reported_as_validation_error(tmp_path: Path) -> None:
    malformed = tmp_path / "malformed.yaml"
    malformed.write_text("version: 1\nbehavior: [\n", encoding="utf-8")

    errors = validate_profile(malformed)

    assert any("invalid YAML" in error for error in errors)
