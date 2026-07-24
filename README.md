# OpenAI Assistants API Sunset Migration Sprint

A bounded, source-backed migration review for teams that still call the deprecated Assistants, Threads, Messages, or Runs endpoints and need a safe path to the Responses API before shutdown.

![Service proof card showing the Assistants API to Responses API migration path, the August 26, 2026 shutdown date, a $195 fixed price, two-business-day turnaround, and four report deliverables](assets/assistants-api-migration-proof.png)

The editable SVG, source verification, accessibility notes, and reproduction command are documented in [ASSET_PROVENANCE.md](ASSET_PROVENANCE.md).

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

See [PROPOSAL.md](PROPOSAL.md), [OFFER.md](OFFER.md), [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md), [PRIVACY_SECURITY.md](PRIVACY_SECURITY.md), [SAMPLE_REPORT.md](SAMPLE_REPORT.md), and [SOURCES.md](SOURCES.md).
