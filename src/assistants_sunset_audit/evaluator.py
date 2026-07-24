"""Deterministic labeled-fixture evaluation for the sunset inventory scanner."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Final, cast

from .scanner import RULES, scan_tree

KNOWN_RULE_IDS: Final[frozenset[str]] = frozenset(rule.rule_id for rule in RULES)


@dataclass(frozen=True, order=True, slots=True)
class LabeledFinding:
    path: str
    rule_id: str

    def to_dict(self) -> dict[str, str]:
        return {"path": self.path, "rule_id": self.rule_id}


@dataclass(frozen=True, slots=True)
class EvalReport:
    schema_version: int
    scanner_version: str
    passed: bool
    scan_complete: bool
    expected_count: int
    actual_count: int
    true_positive_count: int
    false_positive_count: int
    false_negative_count: int
    precision: float
    recall: float
    f1: float
    missing: tuple[LabeledFinding, ...]
    unexpected: tuple[LabeledFinding, ...]
    source_fingerprint: str

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "scanner_version": self.scanner_version,
            "passed": self.passed,
            "scan_complete": self.scan_complete,
            "expected_count": self.expected_count,
            "actual_count": self.actual_count,
            "true_positive_count": self.true_positive_count,
            "false_positive_count": self.false_positive_count,
            "false_negative_count": self.false_negative_count,
            "precision": self.precision,
            "recall": self.recall,
            "f1": self.f1,
            "missing": [item.to_dict() for item in self.missing],
            "unexpected": [item.to_dict() for item in self.unexpected],
            "source_fingerprint": self.source_fingerprint,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"


def _reject_constant(value: str) -> None:
    raise ValueError(f"non-standard JSON constant is not allowed: {value}")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key is not allowed: {key}")
        result[key] = value
    return result


def _load_expectations(path: Path) -> dict[str, frozenset[str]]:
    try:
        parsed: object = json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except json.JSONDecodeError as error:
        raise ValueError(f"invalid expectations JSON: {error.msg}") from error
    if not isinstance(parsed, dict):
        raise ValueError("expectations root must be an object")
    raw = cast(dict[str, object], parsed)
    if set(raw) != {"schema_version", "expected"}:
        raise ValueError("expectations must contain only schema_version and expected")
    if raw["schema_version"] != 1:
        raise ValueError("unsupported expectations schema_version")
    expected_object = raw["expected"]
    if not isinstance(expected_object, dict):
        raise ValueError("expected must be an object keyed by relative file path")
    expected = cast(dict[str, object], expected_object)

    normalized: dict[str, frozenset[str]] = {}
    for raw_path, raw_rules_object in expected.items():
        if not raw_path:
            raise ValueError("every expected path must be a non-empty string")
        posix_path = PurePosixPath(raw_path)
        if posix_path.is_absolute() or ".." in posix_path.parts or "." in posix_path.parts:
            raise ValueError(f"expected path must be a normalized relative path: {raw_path}")
        normalized_path = posix_path.as_posix()
        if normalized_path != raw_path:
            raise ValueError(f"expected path is not normalized: {raw_path}")
        if not isinstance(raw_rules_object, list):
            raise ValueError(f"expected rule list is invalid for {raw_path}")
        raw_rules = cast(list[object], raw_rules_object)
        if not all(isinstance(item, str) for item in raw_rules):
            raise ValueError(f"expected rule list is invalid for {raw_path}")
        rule_ids = cast(list[str], raw_rules)
        if len(rule_ids) != len(set(rule_ids)):
            raise ValueError(f"duplicate expected rule id for {raw_path}")
        unknown = sorted(set(rule_ids) - KNOWN_RULE_IDS)
        if unknown:
            raise ValueError(f"unknown expected rule id for {raw_path}: {', '.join(unknown)}")
        normalized[normalized_path] = frozenset(rule_ids)
    return normalized


def evaluate_fixture(root: Path, expectations_path: Path) -> EvalReport:
    """Evaluate exact path/rule pairs without executing fixtures or emitting their contents."""
    if expectations_path.is_symlink():
        raise ValueError("expectations file must not be a symlink")
    resolved_root = root.resolve(strict=True)
    resolved_expectations = expectations_path.resolve(strict=True)
    if not resolved_root.is_dir():
        raise ValueError("fixture root must be a directory")
    if not resolved_expectations.is_file():
        raise ValueError("expectations path must be a file")

    expected_by_path = _load_expectations(resolved_expectations)
    for relative in expected_by_path:
        candidate = (resolved_root / relative).resolve(strict=True)
        if not candidate.is_file() or not candidate.is_relative_to(resolved_root):
            raise ValueError(f"expected fixture is outside the root or not a file: {relative}")

    scan = scan_tree(resolved_root)
    expected = frozenset(
        LabeledFinding(path=path, rule_id=rule_id)
        for path, rule_ids in expected_by_path.items()
        for rule_id in rule_ids
    )
    actual = frozenset(LabeledFinding(path=item.path, rule_id=item.rule_id) for item in scan.findings)
    true_positives = expected & actual
    missing = tuple(sorted(expected - actual))
    unexpected = tuple(sorted(actual - expected))
    precision = 1.0 if not actual else len(true_positives) / len(actual)
    recall = 1.0 if not expected else len(true_positives) / len(expected)
    f1 = 0.0 if precision + recall == 0 else 2 * precision * recall / (precision + recall)
    passed = scan.scan_complete and not missing and not unexpected
    return EvalReport(
        schema_version=1,
        scanner_version=scan.scanner_version,
        passed=passed,
        scan_complete=scan.scan_complete,
        expected_count=len(expected),
        actual_count=len(actual),
        true_positive_count=len(true_positives),
        false_positive_count=len(unexpected),
        false_negative_count=len(missing),
        precision=round(precision, 6),
        recall=round(recall, 6),
        f1=round(f1, 6),
        missing=missing,
        unexpected=unexpected,
        source_fingerprint=scan.source_fingerprint,
    )
