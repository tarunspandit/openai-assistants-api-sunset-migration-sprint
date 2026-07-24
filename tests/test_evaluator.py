from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from assistants_sunset_audit.eval_cli import main
from assistants_sunset_audit.evaluator import evaluate_fixture

FIXTURES = Path(__file__).parent / "fixtures"
EXPECTATIONS = FIXTURES / "expectations.json"


def _json(path: Path) -> dict[str, Any]:
    payload: object = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(payload, dict)
    return payload


def test_labeled_fixture_evaluation_is_exact_and_deterministic() -> None:
    first = evaluate_fixture(FIXTURES, EXPECTATIONS)
    second = evaluate_fixture(FIXTURES, EXPECTATIONS)
    assert first.to_json() == second.to_json()
    assert first.passed is True
    assert first.scan_complete is True
    assert first.precision == 1.0
    assert first.recall == 1.0
    assert first.f1 == 1.0
    assert first.expected_count == first.actual_count
    assert first.missing == ()
    assert first.unexpected == ()


def test_evaluator_reports_missing_and_unexpected_rules(tmp_path: Path) -> None:
    expectations = tmp_path / "expectations.json"
    expectations.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "expected": {
                    "modern/responses.py": ["assistant-id-field"],
                },
            }
        ),
        encoding="utf-8",
    )
    report = evaluate_fixture(FIXTURES, expectations)
    assert report.passed is False
    assert report.false_negative_count == 1
    assert report.false_positive_count > 0


def test_expectations_reject_duplicate_keys(tmp_path: Path) -> None:
    expectations = tmp_path / "expectations.json"
    expectations.write_text(
        '{"schema_version":1,"expected":{},"expected":{}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate JSON key"):
        evaluate_fixture(FIXTURES, expectations)


def test_expectations_reject_nonstandard_constants(tmp_path: Path) -> None:
    expectations = tmp_path / "expectations.json"
    expectations.write_text(
        '{"schema_version":1,"expected":{},"bad":NaN}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="non-standard JSON constant"):
        evaluate_fixture(FIXTURES, expectations)


def test_expectations_reject_path_traversal(tmp_path: Path) -> None:
    expectations = tmp_path / "expectations.json"
    expectations.write_text(
        '{"schema_version":1,"expected":{"../outside.py":[]}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="normalized relative path"):
        evaluate_fixture(FIXTURES, expectations)


def test_expectations_reject_unknown_rule(tmp_path: Path) -> None:
    expectations = tmp_path / "expectations.json"
    expectations.write_text(
        '{"schema_version":1,"expected":{"modern/responses.py":["unknown"]}}',
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unknown expected rule"):
        evaluate_fixture(FIXTURES, expectations)


def test_eval_cli_writes_result_and_fails_on_mismatch(tmp_path: Path) -> None:
    output = tmp_path / "eval.json"
    assert main([str(FIXTURES), str(EXPECTATIONS), "--json", str(output)]) == 0
    assert _json(output)["passed"] is True

    mismatch = tmp_path / "mismatch.json"
    mismatch.write_text(
        '{"schema_version":1,"expected":{"modern/responses.py":["assistant-id-field"]}}',
        encoding="utf-8",
    )
    assert main([str(FIXTURES), str(mismatch)]) == 2


def test_eval_cli_reports_invalid_schema(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    invalid = tmp_path / "invalid.json"
    invalid.write_text('{"schema_version":2,"expected":{}}', encoding="utf-8")
    assert main([str(FIXTURES), str(invalid)]) == 1
    assert "unsupported expectations schema_version" in capsys.readouterr().err
