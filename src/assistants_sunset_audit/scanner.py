"""Deterministic source inventory for deprecated OpenAI Assistants API usage."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Final, Literal

Severity = Literal["critical", "high", "medium", "low"]


@dataclass(frozen=True, slots=True)
class Rule:
    rule_id: str
    title: str
    severity: Severity
    pattern: re.Pattern[str]
    migration_note: str


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    title: str
    severity: Severity
    path: str
    line: int
    column: int
    migration_note: str


@dataclass(frozen=True, slots=True)
class ScanReport:
    schema_version: int
    scanner_version: str
    root_name: str
    files_scanned: int
    files_skipped: int
    findings: tuple[Finding, ...]
    source_fingerprint: str

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "scanner_version": self.scanner_version,
            "root_name": self.root_name,
            "files_scanned": self.files_scanned,
            "files_skipped": self.files_skipped,
            "finding_count": len(self.findings),
            "findings": [asdict(item) for item in self.findings],
            "source_fingerprint": self.source_fingerprint,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"

    def to_markdown(self) -> str:
        lines = [
            "# Assistants API sunset inventory",
            "",
            f"- Files scanned: **{self.files_scanned}**",
            f"- Files skipped: **{self.files_skipped}**",
            f"- Findings: **{len(self.findings)}**",
            f"- Source fingerprint: `{self.source_fingerprint}`",
            "",
        ]
        if not self.findings:
            lines.append("No deprecated Assistants API indicators were found in the scanned files.")
            return "\n".join(lines) + "\n"
        lines.extend(
            [
                "| Severity | Rule | Location | Migration note |",
                "|---|---|---|---|",
            ]
        )
        for item in self.findings:
            location = f"`{item.path}:{item.line}:{item.column}`"
            lines.append(
                f"| {item.severity} | `{item.rule_id}` {item.title} | {location} | "
                f"{item.migration_note} |"
            )
        return "\n".join(lines) + "\n"


RULES: Final[tuple[Rule, ...]] = (
    Rule(
        "python-beta-assistants",
        "Python Assistants client",
        "critical",
        re.compile(r"\b(?:client|openai)\.beta\.assistants\b"),
        "Map assistant configuration to prompts, tools, and response inputs.",
    ),
    Rule(
        "python-beta-threads",
        "Python Threads client",
        "critical",
        re.compile(r"\b(?:client|openai)\.beta\.threads(?:\.[A-Za-z_][A-Za-z0-9_]*)*\b"),
        "Replace thread/run orchestration with Responses and explicit conversation state.",
    ),
    Rule(
        "http-assistants-endpoint",
        "Assistants REST endpoint",
        "critical",
        re.compile(r"/v1/assistants(?:/|\b)"),
        "Replace direct Assistants endpoint calls with the supported Responses design.",
    ),
    Rule(
        "http-threads-endpoint",
        "Threads, Messages, or Runs REST endpoint",
        "critical",
        re.compile(r"/v1/threads(?:/|\b)"),
        "Map thread/message/run lifecycle behavior to Responses and Conversations primitives.",
    ),
    Rule(
        "assistants-beta-header",
        "Assistants v2 beta header",
        "high",
        re.compile(r"[\"']?OpenAI-Beta[\"']?\s*[:=]\s*[\"']?assistants=v2", re.IGNORECASE),
        "Remove the Assistants beta header after deprecated endpoint calls are gone.",
    ),
    Rule(
        "assistant-id-field",
        "Assistant identifier dependency",
        "medium",
        re.compile(r"\bassistant_id\b"),
        "Document how persisted assistant identifiers will be replaced or retired.",
    ),
    Rule(
        "thread-run-id-field",
        "Thread or run identifier dependency",
        "medium",
        re.compile(r"\b(?:thread_id|run_id)\b"),
        "Review persistence, replay, and idempotency assumptions before changing state handling.",
    ),
    Rule(
        "assistant-object-id",
        "Stored Assistants object identifier",
        "low",
        re.compile(r"\b(?:asst|thread|run)_[A-Za-z0-9_-]{6,}\b"),
        "Treat stored legacy object IDs as inventory and keep production values private.",
    ),
)

SUPPORTED_SUFFIXES: Final[frozenset[str]] = frozenset(
    {
        ".cjs",
        ".cs",
        ".go",
        ".java",
        ".js",
        ".json",
        ".jsx",
        ".mjs",
        ".php",
        ".py",
        ".rb",
        ".ts",
        ".tsx",
        ".yaml",
        ".yml",
    }
)
SKIP_DIRS: Final[frozenset[str]] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "node_modules",
        "dist",
        "build",
        "vendor",
    }
)


def _iter_source_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith(".") for part in relative.parts[:-1]):
            continue
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        yield path


def scan_tree(root: Path, *, max_file_bytes: int = 1_000_000) -> ScanReport:
    """Scan without network calls, source execution, symlink traversal, or source emission."""
    resolved_root = root.resolve(strict=True)
    if not resolved_root.is_dir():
        raise ValueError(f"scan root is not a directory: {root}")
    if max_file_bytes < 1:
        raise ValueError("max_file_bytes must be positive")

    findings: list[Finding] = []
    source_hasher = hashlib.sha256()
    scanned = 0
    skipped = 0

    for path in _iter_source_files(resolved_root):
        try:
            size = path.stat().st_size
            if size > max_file_bytes:
                skipped += 1
                continue
            raw = path.read_bytes()
            text = raw.decode("utf-8")
        except (OSError, UnicodeDecodeError):
            skipped += 1
            continue

        relative = path.relative_to(resolved_root).as_posix()
        scanned += 1
        source_hasher.update(relative.encode("utf-8"))
        source_hasher.update(b"\0")
        source_hasher.update(hashlib.sha256(raw).digest())

        for line_number, line in enumerate(text.splitlines(), start=1):
            for rule in RULES:
                for match in rule.pattern.finditer(line):
                    findings.append(
                        Finding(
                            rule_id=rule.rule_id,
                            title=rule.title,
                            severity=rule.severity,
                            path=relative,
                            line=line_number,
                            column=match.start() + 1,
                            migration_note=rule.migration_note,
                        )
                    )

    ordered = tuple(
        sorted(
            findings,
            key=lambda item: (item.path, item.line, item.column, item.rule_id),
        )
    )
    return ScanReport(
        schema_version=1,
        scanner_version="0.1.0",
        root_name=resolved_root.name,
        files_scanned=scanned,
        files_skipped=skipped,
        findings=ordered,
        source_fingerprint=source_hasher.hexdigest(),
    )
