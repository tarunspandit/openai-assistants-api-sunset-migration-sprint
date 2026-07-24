# Scanner rules and limitations

The CLI is a deterministic first-pass inventory for sanitized source snapshots. It does not call the OpenAI API and does not claim to prove migration completeness.

## Rules

| Rule | Severity | What it inventories |
|---|---:|---|
| `python-beta-assistants` | critical | Python SDK calls through `client.beta.assistants` or `openai.beta.assistants` |
| `python-beta-threads` | critical | Python SDK calls through `client.beta.threads`, including messages and runs |
| `http-assistants-endpoint` | critical | Direct `/v1/assistants` HTTP usage |
| `http-threads-endpoint` | critical | Direct `/v1/threads` HTTP usage, including nested messages and runs |
| `assistants-beta-header` | high | The `OpenAI-Beta: assistants=v2` compatibility header |
| `assistant-id-field` | medium | Persisted or passed `assistant_id` fields |
| `thread-run-id-field` | medium | Persisted or passed `thread_id` or `run_id` fields |
| `assistant-object-id` | low | Assistants-era object identifiers embedded in fixtures or configuration |

## Safety properties

- No network calls.
- No source execution or imports from the scanned project.
- No symlink traversal.
- Hidden directories and common dependency/build directories are skipped.
- Individual file size is bounded.
- Reports omit source snippets and include only relative locations, rule metadata, and a source fingerprint.
- Results are stably sorted for repeatable review and diffing.

## Known limitations

- Dynamically generated endpoint strings may not be detected.
- Wrapper libraries and renamed SDK clients may require custom review.
- A match shows migration inventory, not necessarily a defect.
- A clean report does not prove the integration has no Assistants API dependency.
- Tool behavior, data retention, state handling, and model-output equivalence still require current official documentation, deterministic fixtures, and human review.

The paid sprint uses this inventory as one input to the file-referenced migration map, blocker list, and test/rollout plan.
