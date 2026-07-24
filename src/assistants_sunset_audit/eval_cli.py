"""CLI for deterministic scanner evaluation fixtures."""

from __future__ import annotations

import argparse
import os
import sys
import tempfile
from collections.abc import Sequence
from pathlib import Path

from .evaluator import evaluate_fixture


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="assistants-sunset-eval",
        description="Evaluate the Assistants sunset scanner against labeled local fixtures.",
    )
    parser.add_argument("root", type=Path, help="fixture directory to scan")
    parser.add_argument("expectations", type=Path, help="strict expectations JSON")
    parser.add_argument("--json", type=Path, dest="json_path", help="write evaluation JSON")
    return parser


def _write_atomic(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        report = evaluate_fixture(args.root, args.expectations)
        serialized = report.to_json()
        if args.json_path:
            _write_atomic(args.json_path, serialized)
        else:
            sys.stdout.write(serialized)
    except (OSError, ValueError) as error:
        print(f"assistants-sunset-eval: {error}", file=sys.stderr)
        return 1
    return 0 if report.passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
