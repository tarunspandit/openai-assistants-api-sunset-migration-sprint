from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from assistants_sunset_audit.cli import main
from assistants_sunset_audit.scanner import RULES, scan_tree

FIXTURES = Path(__file__).parent / "fixtures"


def _json(path: Path) -> dict[str, Any]:
    payload: object = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(payload, dict)
    return payload


def test_scan_is_deterministic_and_finds_migration_workstreams() -> None:
    first = scan_tree(FIXTURES)
    second = scan_tree(FIXTURES)
    assert first.to_json() == second.to_json()
    assert first.to_sarif() == second.to_sarif()
    assert first.scan_complete is True
    assert first.files_scanned == first.files_discovered
    rule_ids = {item.rule_id for item in first.findings}
    assert {rule.rule_id for rule in RULES}.issubset(rule_ids)
    workstreams = {str(item["workstream"]) for item in first.workstream_summaries()}
    assert workstreams == {
        "assistant_definition",
        "conversation_state",
        "files",
        "legacy_transport",
        "streaming",
        "tooling",
    }


def test_source_content_is_not_emitted() -> None:
    report = scan_tree(FIXTURES)
    for serialized in (report.to_json(), report.to_markdown(), report.to_sarif()):
        assert "client.beta" not in serialized
        assert "sdk.beta" not in serialized
        assert "OpenAI-Beta" not in serialized
        assert "example123" not in serialized


def test_sarif_is_valid_and_uses_relative_encoded_paths() -> None:
    payload: object = json.loads(scan_tree(FIXTURES).to_sarif())
    assert isinstance(payload, dict)
    assert payload["version"] == "2.1.0"
    runs = payload["runs"]
    assert isinstance(runs, list)
    run = runs[0]
    assert isinstance(run, dict)
    results = run["results"]
    assert isinstance(results, list)
    assert results
    for result in results:
        assert isinstance(result, dict)
        locations = result["locations"]
        assert isinstance(locations, list)
        location = locations[0]
        assert isinstance(location, dict)
        physical = location["physicalLocation"]
        assert isinstance(physical, dict)
        artifact = physical["artifactLocation"]
        assert isinstance(artifact, dict)
        uri = artifact["uri"]
        assert isinstance(uri, str)
        assert not uri.startswith("/")
        assert ".." not in uri.split("/")


def test_hidden_directories_lockfiles_and_symlinks_are_skipped(tmp_path: Path) -> None:
    hidden = tmp_path / ".git"
    hidden.mkdir()
    (hidden / "ignored.py").write_text("client.beta.assistants.list()", encoding="utf-8")
    (tmp_path / "package-lock.json").write_text('{"text":"client.beta.assistants.list()"}', encoding="utf-8")
    visible = tmp_path / "app.py"
    visible.write_text("client.responses.create(input='ok')", encoding="utf-8")
    link = tmp_path / "linked.py"
    try:
        link.symlink_to(hidden / "ignored.py")
    except OSError:
        pytest.skip("symlinks unavailable")
    report = scan_tree(tmp_path)
    assert report.files_discovered == 1
    assert report.files_scanned == 1
    assert report.findings == ()


def test_symlink_root_is_rejected(tmp_path: Path) -> None:
    target = tmp_path / "target"
    target.mkdir()
    link = tmp_path / "root-link"
    try:
        link.symlink_to(target, target_is_directory=True)
    except OSError:
        pytest.skip("symlinks unavailable")
    with pytest.raises(ValueError, match="must not be a symlink"):
        scan_tree(link)


def test_large_files_make_scan_incomplete(tmp_path: Path) -> None:
    (tmp_path / "large.py").write_text("x" * 100, encoding="utf-8")
    report = scan_tree(tmp_path, max_file_bytes=10)
    assert report.files_discovered == 1
    assert report.files_scanned == 0
    assert report.files_skipped == 1
    assert report.scan_complete is False


def test_file_cap_is_deterministic_and_incomplete(tmp_path: Path) -> None:
    for name in ("b.py", "a.py", "c.py"):
        (tmp_path / name).write_text("client.responses.create()", encoding="utf-8")
    report = scan_tree(tmp_path, max_files=2)
    assert report.files_discovered == 3
    assert report.files_scanned == 2
    assert report.files_skipped == 1
    assert report.scan_complete is False


def test_cli_writes_json_markdown_sarif_and_can_fail_closed(tmp_path: Path) -> None:
    json_path = tmp_path / "report.json"
    md_path = tmp_path / "report.md"
    sarif_path = tmp_path / "report.sarif"
    result = main(
        [
            str(FIXTURES),
            "--json",
            str(json_path),
            "--markdown",
            str(md_path),
            "--sarif",
            str(sarif_path),
            "--fail-on",
            "critical",
        ]
    )
    assert result == 2
    assert _json(json_path)["finding_count"] >= 14
    assert "Migration workstreams" in md_path.read_text(encoding="utf-8")
    assert _json(sarif_path)["version"] == "2.1.0"


def test_cli_fails_on_incomplete_scan_before_severity(tmp_path: Path) -> None:
    (tmp_path / "a.py").write_text("client.beta.assistants.list()", encoding="utf-8")
    (tmp_path / "b.py").write_text("client.beta.assistants.list()", encoding="utf-8")
    assert main([str(tmp_path), "--max-files", "1", "--fail-on", "critical"]) == 3
    assert (
        main(
            [
                str(tmp_path),
                "--max-files",
                "1",
                "--no-fail-incomplete",
                "--fail-on",
                "critical",
            ]
        )
        == 2
    )


@pytest.mark.parametrize(
    ("option", "value"),
    (("--max-file-bytes", "0"), ("--max-files", "0")),
)
def test_invalid_limits_are_reported(
    option: str,
    value: str,
    capsys: pytest.CaptureFixture[str],
) -> None:
    result = main([str(FIXTURES), option, value])
    assert result == 1
    assert "must be positive" in capsys.readouterr().err
