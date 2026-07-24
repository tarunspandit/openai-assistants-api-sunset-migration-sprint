"""Command-line interface for assistants-sunset-audit."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Final, cast

from .scanner import ScanReport, Severity, scan_tree

SEVERITY_ORDER: Final[dict[Severity, int]] = {
    "low": 1,
    "medium": 2,
    "high": 3,
    "critical": 4,
}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="assistants-sunset-audit",
        description="Inventory deprecated OpenAI Assistants API usage without credentials.",
    )
    parser.add_argument("root", type=Path, help="source directory to scan")
    parser.add_argument("--json", type=Path, dest="json_path", help="write deterministic JSON")
    parser.add_argument("--markdown", type=Path, dest="markdown_path", help="write Markdown")
    parser.add_argument(
        "--max-file-bytes",
        type=int,
        default=1_000_000,
        help="skip individual files larger than this limit",
    )
    parser.add_argument(
        "--fail-on",
        choices=("never", "low", "medium", "high", "critical"),
        default="never",
        help="exit 2 when a finding at or above this severity is present",
    )
    return parser


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def _should_fail(report: ScanReport, threshold: str) -> bool:
    if threshold == "never":
        return False
    typed_threshold = cast(Severity, threshold)
    threshold_value = SEVERITY_ORDER[typed_threshold]
    return any(SEVERITY_ORDER[item.severity] >= threshold_value for item in report.findings)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        report = scan_tree(args.root, max_file_bytes=args.max_file_bytes)
    except (OSError, ValueError) as error:
        print(f"assistants-sunset-audit: {error}", file=sys.stderr)
        return 1

    if args.json_path:
        _write(args.json_path, report.to_json())
    if args.markdown_path:
        _write(args.markdown_path, report.to_markdown())
    if not args.json_path and not args.markdown_path:
        sys.stdout.write(report.to_json())
    return 2 if _should_fail(report, args.fail_on) else 0


if __name__ == "__main__":
    raise SystemExit(main())
