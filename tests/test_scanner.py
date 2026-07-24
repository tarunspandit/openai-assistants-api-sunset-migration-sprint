from __future__ import annotations

import json
from pathlib import Path

import pytest

from assistants_sunset_audit.cli import main
from assistants_sunset_audit.scanner import scan_tree

FIXTURES = Path(__file__).parent / "fixtures"


def test_scan_is_deterministic_and_finds_legacy_usage() -> None:
    first = scan_tree(FIXTURES)
    second = scan_tree(FIXTURES)
    assert first.to_json() == second.to_json()
    assert first.files_scanned == 3
    rule_ids = {item.rule_id for item in first.findings}
    assert {
        "python-beta-assistants",
        "python-beta-threads",
        "assistants-beta-header",
        "http-threads-endpoint",
        "assistant-id-field",
        "thread-run-id-field",
    }.issubset(rule_ids)


def test_source_content_is_not_emitted() -> None:
    report = scan_tree(FIXTURES)
    serialized = report.to_json()
    assert "client.beta" not in serialized
    assert "OpenAI-Beta" not in serialized


def test_hidden_directories_and_symlinks_are_skipped(tmp_path: Path) -> None:
    hidden = tmp_path / ".git"
    hidden.mkdir()
    (hidden / "ignored.py").write_text("client.beta.assistants.list()", encoding="utf-8")
    visible = tmp_path / "app.py"
    visible.write_text("client.responses.create(input='ok')", encoding="utf-8")
    link = tmp_path / "linked.py"
    try:
        link.symlink_to(hidden / "ignored.py")
    except OSError:
        pytest.skip("symlinks unavailable")
    report = scan_tree(tmp_path)
    assert report.files_scanned == 1
    assert report.findings == ()


def test_large_files_are_skipped(tmp_path: Path) -> None:
    (tmp_path / "large.py").write_text("x" * 100, encoding="utf-8")
    report = scan_tree(tmp_path, max_file_bytes=10)
    assert report.files_scanned == 0
    assert report.files_skipped == 1


def test_cli_writes_json_and_markdown_and_can_fail_closed(tmp_path: Path) -> None:
    json_path = tmp_path / "report.json"
    md_path = tmp_path / "report.md"
    result = main(
        [
            str(FIXTURES),
            "--json",
            str(json_path),
            "--markdown",
            str(md_path),
            "--fail-on",
            "critical",
        ]
    )
    assert result == 2
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["finding_count"] >= 4
    assert "Assistants API sunset inventory" in md_path.read_text(encoding="utf-8")


def test_invalid_file_limit_is_reported(capsys: pytest.CaptureFixture[str]) -> None:
    result = main([str(FIXTURES), "--max-file-bytes", "0"])
    assert result == 1
    assert "must be positive" in capsys.readouterr().err
