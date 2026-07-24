# OpenAI Assistants API Sunset Migration Sprint

A bounded, source-backed migration review for teams that still call the deprecated Assistants, Threads, Messages, or Runs endpoints and need a safe path to the Responses API before shutdown.

**Fixed price:** $195  
**Turnaround:** two business days after funded start and receipt of a sanitized source snapshot  
**Scope:** one integration, up to 12,000 relevant source lines, one deployment target

## What you receive

- `MIGRATION_MAP.md` mapping current Assistants objects and calls to the target Responses/Conversations design
- `BLOCKERS.md` with file-referenced findings, severity, and recommended order
- `TOOLS_AND_FILES_CHECKLIST.md` covering function calling, file search, vector stores, streaming, and state handling used by the reviewed integration
- `TEST_AND_ROLLOUT_PLAN.md` with deterministic fixtures, acceptance tests, rollout steps, and rollback conditions
- one clarification pass on the delivered report

## Why this exists now

OpenAI's official documentation marks the Assistants API as deprecated and says it will shut down on **August 26, 2026**. This sprint turns that deadline into a prioritized migration plan without requiring production credentials or customer data.

This is a readiness and migration-planning service. It does not guarantee equivalent model behavior, production approval, uptime, cost savings, or a successful deployment.

## Safe intake

Open the public intake issue with only non-sensitive metadata. Do **not** paste source code, API keys, private repository links, customer data, prompts containing confidential information, production logs, billing details, or unpublished security findings.

No work starts until scope is confirmed and funded through an owner-controlled existing payment or contracting path outside GitHub.

## Boundaries

No production API keys. No account, organization, billing, model-access, or data-retention setting changes. No production deployment. No customer-data migration. No legal or compliance certification. No penetration testing. No implementation work unless separately scoped. No review of code the buyer is not authorized to share.

This repository is an independent service description and is not affiliated with or endorsed by OpenAI.

## Credential-free inventory CLI

The repository includes `assistants-sunset-audit`, a deterministic local scanner that inventories common Assistants, Threads, Messages, and Runs usage without API credentials or network calls.

```bash
python -m pip install .
assistants-sunset-audit ./sanitized-source \
  --json migration-inventory.json \
  --markdown migration-inventory.md \
  --fail-on critical
```

Reports contain relative paths, line/column locations, rule metadata, and a source fingerprint—not source snippets. The scanner does not execute the reviewed project, follow symlinks, or inspect common dependency/build directories. See [SCANNER_RULES.md](SCANNER_RULES.md), [SECURITY.md](SECURITY.md), and [examples/sample-report.json](examples/sample-report.json).

This scanner is evidence for the bounded readiness service; it is not a complete migration, a guarantee that every dynamic call site is detected, or a replacement for tests and human review.

See [PROPOSAL.md](PROPOSAL.md), [OFFER.md](OFFER.md), [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md), [PRIVACY_SECURITY.md](PRIVACY_SECURITY.md), [SAMPLE_REPORT.md](SAMPLE_REPORT.md), and [SOURCES.md](SOURCES.md).
