# OpenAI Assistants API Sunset Migration Sprint

A bounded, source-backed migration review for teams that still call deprecated Assistants, Threads, Messages, or Runs APIs and need a safe path to the Responses API before shutdown.

**Fixed price:** 195 USD  
**Turnaround:** two business days after funded start and receipt of a sanitized source snapshot  
**Scope:** one integration, up to 12,000 relevant source lines, one deployment target

## What the buyer receives

- `MIGRATION_MAP.md` mapping current Assistants objects and calls to a target Responses/state design
- `BLOCKERS.md` with file-referenced findings, severity, workstream, and recommended order
- `TOOLS_AND_FILES_CHECKLIST.md` covering tools, files, vector stores, streaming, and state handling
- `TEST_AND_ROLLOUT_PLAN.md` with deterministic fixtures, acceptance tests, rollout steps, and rollback conditions
- one clarification pass on the delivered report

OpenAI's official documentation marks the Assistants API as deprecated and states that it will shut down on **August 26, 2026**. The service turns that deadline into a prioritized migration plan without requiring production credentials or customer data.

This is a readiness and migration-planning service. It does not guarantee equivalent model behavior, production approval, uptime, cost savings, or a successful deployment.

## Credential-free audit CLI

Version 0.2.0 adds a deterministic local inventory and evaluation harness:

- JSON and Markdown reports for human review
- SARIF 2.1.0 for code-scanning workflows
- workstream summaries for transport, assistant configuration, state, tools, files, and streaming
- fail-closed file-count and file-size limits
- labeled-fixture precision/recall evaluation
- no network calls, project execution, symlink traversal, or source snippets in reports

```bash
python -m pip install .
assistants-sunset-audit ./sanitized-source \
  --json migration-inventory.json \
  --markdown migration-inventory.md \
  --sarif migration-inventory.sarif \
  --fail-on critical
```

Exit codes:

| Code | Meaning |
|---:|---|
| `0` | complete scan; no finding reached the configured threshold |
| `1` | invalid input, unreadable output, or scanner error |
| `2` | complete scan with a finding at or above `--fail-on` |
| `3` | incomplete scan because a supported file was skipped; disable only with `--no-fail-incomplete` after review |

## Deterministic evaluation harness

The repository includes labeled fixtures covering legacy SDK calls, direct HTTP endpoints, state IDs, polling, streaming, Code Interpreter, File Search, vector stores, and a clean Responses example.

```bash
assistants-sunset-eval \
  tests/fixtures \
  tests/fixtures/expectations.json \
  --json evaluation.json
```

The evaluator fails on missing or unexpected path/rule pairs. Its JSON parser rejects duplicate keys, non-standard numeric constants, unknown rules, and path traversal. Fixture source is never executed or emitted.

## CI example

```yaml
- name: Audit Assistants API dependencies
  run: |
    python -m pip install .
    assistants-sunset-audit . \
      --sarif assistants-sunset.sarif \
      --json assistants-sunset.json \
      --fail-on critical
- name: Verify scanner fixtures
  run: assistants-sunset-eval tests/fixtures tests/fixtures/expectations.json
```

Run this on a sanitized checkout. Uploading SARIF to a hosted code-scanning service may disclose relative paths and finding locations to that service; review your organization's data policy first.

## Safe intake and boundaries

Open the public intake issue with only non-sensitive metadata. Do **not** paste source code, API keys, private repository links, customer data, confidential prompts, production logs, billing details, or unpublished security findings.

No work starts until scope is confirmed and funded through an owner-controlled existing payment or contracting path outside GitHub.

No production API keys. No account, organization, billing, model-access, or data-retention setting changes. No production deployment. No customer-data migration. No legal or compliance certification. No penetration testing. No implementation work unless separately scoped. No review of code the buyer is not authorized to share.

This repository is an independent service description and is not affiliated with or endorsed by OpenAI.

See [SCANNER_RULES.md](SCANNER_RULES.md), [SECURITY.md](SECURITY.md), [PRIVACY_SECURITY.md](PRIVACY_SECURITY.md), [SOURCES.md](SOURCES.md), [PROPOSAL.md](PROPOSAL.md), [OFFER.md](OFFER.md), and [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md).
