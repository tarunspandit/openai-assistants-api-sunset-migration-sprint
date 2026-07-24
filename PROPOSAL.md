# Ready-to-send proposal

## OpenAI Assistants API Sunset Migration Sprint — $195 fixed

**Buyer / platform:** a maintainer or small engineering team with one existing OpenAI Assistants API integration. This proposal can be sent through an existing owner-controlled contracting channel after the buyer is qualified. GitHub is used only for public proof and privacy-safe intake.

OpenAI's current official documentation marks the Assistants API as deprecated and states that it will shut down on **August 26, 2026**. The risky part of migration is not simply replacing one endpoint: it is preserving the integration's state model, tool calls, file handling, streaming behavior, tests, and rollback path.

I will review one sanitized integration and deliver a file-referenced migration plan from Assistants / Threads / Messages / Runs to the current Responses API and Conversations design.

## Commercial terms

- **Price:** $195 fixed
- **Turnaround:** two business days after funded start and receipt of a sanitized source snapshot
- **Included scope:** one integration, up to 12,000 relevant source lines, one deployment target
- **Clarification:** one written clarification pass within three business days after delivery
- **Payment path:** an existing owner-controlled contracting or payment path agreed with the buyer; no account or payout changes are required

## Deliverables

1. Current-call and object inventory covering only the Assistants features actually used.
2. File-referenced migration map to Responses API / Conversations equivalents or redesign decisions.
3. Prioritized blocker report with severity, evidence, impact, recommendation, and validation method.
4. Tools, files, vector-store, streaming, and state-compatibility checklist.
5. Deterministic fixtures and acceptance-test cases for behavior that must survive migration.
6. Staged rollout and rollback plan with explicit stop conditions.

## Exclusions

No production deployment; production credentials; customer data; confidential prompts; account, organization, billing, model-access, retention, or payout changes; bulk data export or migration; legal/compliance certification; penetration testing; guaranteed output parity; or unscoped implementation.

## Proof

The public package includes:

- a bounded service definition in `OFFER.md`;
- independent-source references in `SOURCES.md`;
- explicit privacy and security boundaries in `PRIVACY_SECURITY.md`;
- objective acceptance criteria in `ACCEPTANCE_CRITERIA.md`; and
- a representative, non-client sample in `SAMPLE_REPORT.md`.

The package contains no client code, production data, credentials, fabricated case studies, or claims of OpenAI affiliation.

## Acceptance criteria

The delivery is accepted when:

- every in-scope Assistants endpoint, object, and state transition used by the reviewed integration is inventoried;
- every migration decision is tied to a file reference or clearly identified missing evidence;
- every critical or high finding includes impact, recommendation, and a deterministic validation step;
- the test plan covers the in-scope tool, file, streaming, and state behavior;
- rollout and rollback stop conditions are explicit; and
- no secret, private, or customer data appears in the public package or report.

## Attachments

- `OFFER.md`
- `ACCEPTANCE_CRITERIA.md`
- `PRIVACY_SECURITY.md`
- `SAMPLE_REPORT.md`
- `SOURCES.md`
- Public buyer-intake issue after repository publication

## Buyer reply

A qualified buyer can reply with only: language/framework, approximate relevant source-line count, Assistants features used, deployment type, desired start date, confirmation of authorization to share the reviewed source, and whether an existing payment or contracting path is available. Sensitive material must not be posted publicly.

## Named cash event

A qualified buyer confirms scope and funds one **$195 OpenAI Assistants API Sunset Migration Sprint**.
