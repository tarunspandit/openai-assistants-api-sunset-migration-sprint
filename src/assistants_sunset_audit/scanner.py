"""Deterministic source inventory for deprecated OpenAI Assistants API usage."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Final, Literal, TypedDict
from urllib.parse import quote

Severity = Literal["critical", "high", "medium", "low"]
Workstream = Literal[
    "assistant_definition",
    "conversation_state",
    "files",
    "legacy_transport",
    "streaming",
    "tooling",
]


class WorkstreamSummary(TypedDict):
    workstream: Workstream
    finding_count: int
    highest_severity: Severity
    rule_ids: list[str]


SEVERITY_RANK: Final[dict[Severity, int]] = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}
SARIF_LEVEL: Final[dict[Severity, str]] = {
    "low": "note",
    "medium": "warning",
    "high": "error",
    "critical": "error",
}


@dataclass(frozen=True, slots=True)
class Rule:
    rule_id: str
    title: str
    severity: Severity
    workstream: Workstream
    pattern: re.Pattern[str]
    migration_note: str
    replacement: str


@dataclass(frozen=True, slots=True)
class Finding:
    rule_id: str
    title: str
    severity: Severity
    workstream: Workstream
    path: str
    line: int
    column: int
    migration_note: str
    replacement: str

    def to_dict(self) -> dict[str, object]:
        return {
            "rule_id": self.rule_id,
            "title": self.title,
            "severity": self.severity,
            "workstream": self.workstream,
            "path": self.path,
            "line": self.line,
            "column": self.column,
            "migration_note": self.migration_note,
            "replacement": self.replacement,
        }


@dataclass(frozen=True, slots=True)
class ScanReport:
    schema_version: int
    scanner_version: str
    root_name: str
    files_discovered: int
    files_scanned: int
    files_skipped: int
    scan_complete: bool
    max_files: int
    findings: tuple[Finding, ...]
    source_fingerprint: str

    def workstream_summaries(self) -> tuple[WorkstreamSummary, ...]:
        summaries: list[WorkstreamSummary] = []
        for workstream in WORKSTREAM_ORDER:
            items = tuple(item for item in self.findings if item.workstream == workstream)
            if not items:
                continue
            highest = max(items, key=lambda item: SEVERITY_RANK[item.severity]).severity
            summaries.append(
                {
                    "workstream": workstream,
                    "finding_count": len(items),
                    "highest_severity": highest,
                    "rule_ids": sorted({item.rule_id for item in items}),
                }
            )
        return tuple(summaries)

    def to_dict(self) -> dict[str, object]:
        return {
            "schema_version": self.schema_version,
            "scanner_version": self.scanner_version,
            "root_name": self.root_name,
            "files_discovered": self.files_discovered,
            "files_scanned": self.files_scanned,
            "files_skipped": self.files_skipped,
            "scan_complete": self.scan_complete,
            "max_files": self.max_files,
            "finding_count": len(self.findings),
            "workstreams": list(self.workstream_summaries()),
            "findings": [item.to_dict() for item in self.findings],
            "source_fingerprint": self.source_fingerprint,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n"

    def to_markdown(self) -> str:
        status = "complete" if self.scan_complete else "incomplete — review skipped files"
        lines = [
            "# Assistants API sunset inventory",
            "",
            f"- Files discovered: **{self.files_discovered}**",
            f"- Files scanned: **{self.files_scanned}**",
            f"- Files skipped: **{self.files_skipped}**",
            f"- Scan status: **{status}**",
            f"- Findings: **{len(self.findings)}**",
            f"- Source fingerprint: `{self.source_fingerprint}`",
            "",
        ]
        summaries = self.workstream_summaries()
        if summaries:
            lines.extend(
                [
                    "## Migration workstreams",
                    "",
                    "| Workstream | Findings | Highest severity | Rules |",
                    "|---|---:|---|---|",
                ]
            )
            for summary in summaries:
                rules = ", ".join(f"`{item}`" for item in summary["rule_ids"])
                lines.append(
                    f"| {summary['workstream']} | {summary['finding_count']} | "
                    f"{summary['highest_severity']} | {rules} |"
                )
            lines.append("")
        if not self.findings:
            lines.append("No deprecated Assistants API indicators were found in the scanned files.")
            return "\n".join(lines) + "\n"
        lines.extend(
            [
                "## Findings",
                "",
                "| Severity | Workstream | Rule | Location | Recommended replacement |",
                "|---|---|---|---|---|",
            ]
        )
        for item in self.findings:
            location = f"`{item.path}:{item.line}:{item.column}`"
            lines.append(
                f"| {item.severity} | {item.workstream} | `{item.rule_id}` {item.title} | "
                f"{location} | {item.replacement} |"
            )
        return "\n".join(lines) + "\n"

    def to_sarif(self) -> str:
        rule_index = {rule.rule_id: rule for rule in RULES}
        used_rule_ids = sorted({item.rule_id for item in self.findings})
        sarif_rules = [
            {
                "id": rule_id,
                "name": rule_index[rule_id].title,
                "shortDescription": {"text": rule_index[rule_id].title},
                "fullDescription": {"text": rule_index[rule_id].migration_note},
                "help": {"text": rule_index[rule_id].replacement},
                "properties": {
                    "severity": rule_index[rule_id].severity,
                    "workstream": rule_index[rule_id].workstream,
                },
            }
            for rule_id in used_rule_ids
        ]
        results: list[dict[str, object]] = []
        for item in self.findings:
            stable_location = f"{item.path}:{item.line}:{item.column}:{item.rule_id}"
            results.append(
                {
                    "ruleId": item.rule_id,
                    "level": SARIF_LEVEL[item.severity],
                    "message": {
                        "text": f"{item.title}. {item.migration_note}",
                    },
                    "locations": [
                        {
                            "physicalLocation": {
                                "artifactLocation": {"uri": quote(item.path, safe="/._-")},
                                "region": {
                                    "startLine": item.line,
                                    "startColumn": item.column,
                                },
                            }
                        }
                    ],
                    "partialFingerprints": {
                        "primaryLocationLineHash": hashlib.sha256(stable_location.encode("utf-8")).hexdigest()
                    },
                    "properties": {
                        "workstream": item.workstream,
                        "replacement": item.replacement,
                    },
                }
            )
        payload: dict[str, object] = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "assistants-sunset-audit",
                            "version": self.scanner_version,
                            "informationUri": "https://platform.openai.com/docs/assistants/deep-dive/run-lifecycle",
                            "rules": sarif_rules,
                        }
                    },
                    "automationDetails": {"id": self.source_fingerprint},
                    "invocations": [
                        {
                            "executionSuccessful": self.scan_complete,
                            "properties": {
                                "filesDiscovered": self.files_discovered,
                                "filesScanned": self.files_scanned,
                                "filesSkipped": self.files_skipped,
                            },
                        }
                    ],
                    "results": results,
                }
            ],
        }
        return json.dumps(payload, indent=2, sort_keys=True) + "\n"


WORKSTREAM_ORDER: Final[tuple[Workstream, ...]] = (
    "legacy_transport",
    "assistant_definition",
    "conversation_state",
    "tooling",
    "files",
    "streaming",
)

RULES: Final[tuple[Rule, ...]] = (
    Rule(
        "python-beta-assistants",
        "Assistants SDK client",
        "critical",
        "assistant_definition",
        re.compile(r"\b[A-Za-z_$][A-Za-z0-9_$]*\.beta\.assistants\b"),
        "Inventory assistant instructions, model, tools, metadata, and persisted IDs.",
        "Move reusable configuration to versioned prompts or application configuration and call Responses.",
    ),
    Rule(
        "python-beta-threads",
        "Threads SDK client",
        "critical",
        "conversation_state",
        re.compile(r"\b[A-Za-z_$][A-Za-z0-9_$]*\.beta\.threads(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*\b"),
        "Inventory thread, message, run, polling, cancellation, and replay behavior.",
        "Use Responses with explicit input history, previous_response_id, or Conversations after a retention review.",
    ),
    Rule(
        "http-assistants-endpoint",
        "Assistants REST endpoint",
        "critical",
        "legacy_transport",
        re.compile(r"/v1/assistants(?:/|\b)"),
        "Replace direct calls before the deprecated endpoint shuts down.",
        "Use the supported /v1/responses endpoint and current tools APIs.",
    ),
    Rule(
        "http-threads-endpoint",
        "Threads, Messages, or Runs REST endpoint",
        "critical",
        "legacy_transport",
        re.compile(r"/v1/threads(?:/|\b)"),
        "Map the complete thread/message/run lifecycle before replacing transport calls.",
        "Use Responses plus an explicit state strategy; use Conversations only after data-retention review.",
    ),
    Rule(
        "assistants-beta-header",
        "Assistants v2 beta header",
        "high",
        "legacy_transport",
        re.compile(r"[\"']?OpenAI-Beta[\"']?\s*[:=]\s*[\"']?assistants=v2", re.IGNORECASE),
        "Remove the beta header only after deprecated endpoint calls are gone.",
        "Responses requests do not use the Assistants beta header.",
    ),
    Rule(
        "assistant-id-field",
        "Assistant identifier dependency",
        "medium",
        "assistant_definition",
        re.compile(r"\bassistant_id\b"),
        "Document where assistant IDs are stored, looked up, and used for authorization or routing.",
        "Replace assistant-ID lookup with versioned prompt/configuration identifiers owned by the application.",
    ),
    Rule(
        "thread-run-id-field",
        "Thread or run identifier dependency",
        "medium",
        "conversation_state",
        re.compile(r"\b(?:thread_id|run_id)\b"),
        "Review persistence, replay, idempotency, cancellation, and support tooling assumptions.",
        "Define the target response/conversation identifiers and application-side idempotency contract.",
    ),
    Rule(
        "assistant-object-id",
        "Stored Assistants object identifier",
        "low",
        "conversation_state",
        re.compile(r"\b(?:asst|thread|run)_[A-Za-z0-9_-]{6,}\b"),
        "Treat stored legacy object IDs as private inventory and plan retention/deletion handling.",
        "Do not expose production IDs; migrate only the state required by the target design.",
    ),
    Rule(
        "assistants-file-purpose",
        "File uploaded for Assistants",
        "high",
        "files",
        re.compile(r"\bpurpose\s*[:=]\s*[\"']assistants[\"']", re.IGNORECASE),
        "Inventory upload, ownership, deletion, retention, and downstream vector-store use.",
        "Revalidate the supported file purpose and lifecycle for the target Responses/tools workflow.",
    ),
    Rule(
        "vector-store-dependency",
        "Vector store dependency",
        "medium",
        "files",
        re.compile(r"\b(?:vector_store_id|vector_store_ids)\b|\bvs_[A-Za-z0-9_-]{6,}\b"),
        "Inventory vector stores, attached files, chunking, metadata filters, and deletion behavior.",
        "Map existing stores to current File Search configuration and verify data-control requirements.",
    ),
    Rule(
        "code-interpreter-tool",
        "Code Interpreter tool configuration",
        "medium",
        "tooling",
        re.compile(r"\bcode_interpreter\b"),
        "Capture files, generated artifacts, execution assumptions, and retention requirements.",
        "Recreate and test the Code Interpreter tool contract in Responses; verify data-control compatibility.",
    ),
    Rule(
        "file-search-tool",
        "File Search tool configuration",
        "medium",
        "files",
        re.compile(r"\bfile_search\b"),
        "Capture vector-store bindings, citations, ranking expectations, and metadata filtering.",
        "Configure File Search for Responses and regression-test retrieval quality and citations.",
    ),
    Rule(
        "run-polling-helper",
        "Run polling helper",
        "medium",
        "conversation_state",
        re.compile(r"\b(?:create_and_poll|submit_tool_outputs_and_poll|runs\.poll)\b"),
        "Inventory timeouts, retries, cancellation, and terminal-state handling.",
        "Replace run polling with the target Responses request/background/streaming control flow.",
    ),
    Rule(
        "run-streaming-event",
        "Assistants run streaming lifecycle",
        "medium",
        "streaming",
        re.compile(
            r"\b(?:create_and_stream|runs\.stream|thread\.run\."
            r"(?:created|in_progress|requires_action|completed|failed|cancelled|expired))\b"
        ),
        "Inventory every event, terminal state, tool-output handoff, and UI assumption.",
        "Map handlers to current Responses streaming events and add deterministic event-sequence tests.",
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
        ".kt",
        ".kts",
        ".mjs",
        ".php",
        ".py",
        ".rb",
        ".rs",
        ".sh",
        ".swift",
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
SKIP_FILENAMES: Final[frozenset[str]] = frozenset(
    {
        "Cargo.lock",
        "package-lock.json",
        "pnpm-lock.yaml",
        "poetry.lock",
        "uv.lock",
        "yarn.lock",
    }
)


def _iter_source_files(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_symlink() or not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith(".") for part in relative.parts[:-1]):
            continue
        if path.name in SKIP_FILENAMES:
            continue
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        yield path


def scan_tree(
    root: Path,
    *,
    max_file_bytes: int = 1_000_000,
    max_files: int = 10_000,
) -> ScanReport:
    """Scan without network calls, source execution, symlink traversal, or source snippets."""
    if root.is_symlink():
        raise ValueError("scan root must not be a symlink")
    resolved_root = root.resolve(strict=True)
    if not resolved_root.is_dir():
        raise ValueError(f"scan root is not a directory: {root}")
    if max_file_bytes < 1:
        raise ValueError("max_file_bytes must be positive")
    if max_files < 1:
        raise ValueError("max_files must be positive")

    findings: list[Finding] = []
    source_hasher = hashlib.sha256()
    scanned = 0
    skipped = 0
    candidates = tuple(_iter_source_files(resolved_root))

    for index, path in enumerate(candidates):
        if index >= max_files:
            skipped += 1
            continue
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
                            workstream=rule.workstream,
                            path=relative,
                            line=line_number,
                            column=match.start() + 1,
                            migration_note=rule.migration_note,
                            replacement=rule.replacement,
                        )
                    )

    ordered = tuple(
        sorted(
            findings,
            key=lambda item: (item.path, item.line, item.column, item.rule_id),
        )
    )
    return ScanReport(
        schema_version=2,
        scanner_version="0.2.0",
        root_name=resolved_root.name,
        files_discovered=len(candidates),
        files_scanned=scanned,
        files_skipped=skipped,
        scan_complete=skipped == 0,
        max_files=max_files,
        findings=ordered,
        source_fingerprint=source_hasher.hexdigest(),
    )
