# Scanner rules and limitations

The CLI is a deterministic first-pass inventory for sanitized source snapshots. It does not call the OpenAI API, execute project code, or claim migration completeness.

## Rules

| Rule | Severity | Workstream | What it inventories |
|---|---:|---|---|
| `python-beta-assistants` | critical | assistant definition | SDK calls through a `.beta.assistants` client |
| `python-beta-threads` | critical | conversation state | SDK calls through `.beta.threads`, including messages and runs |
| `http-assistants-endpoint` | critical | legacy transport | Direct `/v1/assistants` HTTP usage |
| `http-threads-endpoint` | critical | legacy transport | Direct `/v1/threads` HTTP usage, including nested messages and runs |
| `assistants-beta-header` | high | legacy transport | The `OpenAI-Beta: assistants=v2` compatibility header |
| `assistants-file-purpose` | high | files | Files uploaded with the legacy `assistants` purpose |
| `assistant-id-field` | medium | assistant definition | Persisted or passed `assistant_id` fields |
| `thread-run-id-field` | medium | conversation state | Persisted or passed `thread_id` or `run_id` fields |
| `vector-store-dependency` | medium | files | Vector-store IDs and bindings |
| `code-interpreter-tool` | medium | tooling | Code Interpreter tool configuration |
| `file-search-tool` | medium | files | File Search tool configuration |
| `run-polling-helper` | medium | conversation state | Assistants run polling helpers |
| `run-streaming-event` | medium | streaming | Assistants run streaming methods and lifecycle events |
| `assistant-object-id` | low | conversation state | Assistants-era object identifiers embedded in fixtures or configuration |

A finding is an inventory signal, not automatically a defect. Each finding carries a migration workstream, a review note, and a recommended target direction.

## Safety and determinism

- No network calls, credential lookup, source execution, or imports from the scanned project.
- The scan root itself may not be a symlink; nested symlinks are not followed.
- Hidden directories, common dependency/build directories, and lockfiles are skipped.
- File count and individual file size are bounded.
- A skipped supported file makes the scan incomplete and exits `3` by default.
- Reports omit snippets and values; they contain relative paths, locations, rules, workstreams, and a content-derived fingerprint.
- JSON, Markdown, and SARIF are stably sorted.
- SARIF result fingerprints are derived from relative location and rule identity, not source content.
- Output files are written atomically.

## Evaluation harness

`assistants-sunset-eval` compares exact `(relative path, rule ID)` pairs against a strict JSON manifest. It reports precision, recall, F1, missing labels, and unexpected labels. It rejects duplicate JSON keys, `NaN`/`Infinity`, unknown rules, symlinked manifests, non-normalized paths, and paths outside the fixture root.

The evaluator is for regression control of this scanner. It is not a benchmark of migration quality or a substitute for buyer-specific tests.

## Known limitations

- Dynamically generated endpoints, runtime reflection, encoded strings, or wrappers may not be detected.
- Regex matches can occur in comments, documentation, or test fixtures; human triage is required.
- A clean report does not prove the integration has no Assistants dependency.
- Function schemas, tool output semantics, retrieval quality, data retention, state handling, streaming behavior, and model-output equivalence require current official documentation and buyer-specific deterministic tests.
- Generated reports may reveal repository structure through relative paths and line numbers; treat them as review artifacts.

The paid sprint uses the inventory and evaluation evidence as inputs to the migration map, blocker list, tools/files checklist, and rollout plan.
