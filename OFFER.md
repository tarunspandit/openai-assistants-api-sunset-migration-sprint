# Offer

## Buyer

A maintainer or small engineering team with an existing OpenAI Assistants API integration that must be migrated before the documented August 26, 2026 shutdown.

## Price and turnaround

- Fixed price: **$195**
- Delivery: **two business days** after funded start and receipt of a sanitized source snapshot
- Scope: one integration, up to 12,000 relevant source lines, one deployment target
- Included: one written clarification pass within three business days of delivery

## Deliverables

1. A current-call inventory covering Assistants, Threads, Messages, Runs, Run Steps, vector stores, files, tools, streaming, and state behavior actually used by the reviewed integration.
2. A migration map from each in-scope call and object to the recommended Responses API or Conversations design.
3. File-referenced blockers ranked critical, high, medium, or informational.
4. A tool and file compatibility checklist for the features present in the reviewed code.
5. Deterministic fixtures and acceptance-test cases for behavior that should survive migration.
6. A staged rollout and rollback plan with explicit stop conditions.

## Exclusions

- Production deployment or store submission
- Production credentials, customer data, or confidential prompts
- Account, organization, billing, model-access, retention, or payout changes
- Bulk data export or migration
- Legal, privacy, security, or regulatory certification
- Penetration testing or unauthorized testing
- Guaranteed model-output parity, cost savings, approval, uptime, or deadline completion by a third party
- Implementation work unless separately scoped and funded

## Start conditions

Work starts only after:

- the buyer confirms they are authorized to share the reviewed source;
- scope and delivery target are agreed in writing;
- payment is funded through an existing owner-controlled contracting or payment path; and
- a sanitized source snapshot is supplied through an agreed private channel.

GitHub issues are for non-sensitive intake metadata only.

## Tailored proposal copy

> Your integration has a hard platform deadline, but the risky part is not replacing one endpoint. It is preserving state, tool behavior, file handling, streaming, and rollout safety across the whole call path. I will review one sanitized integration and deliver a file-referenced migration map, prioritized blockers, deterministic acceptance tests, and a rollout/rollback plan within two business days. The fixed price is $195. I do not need production keys, customer data, or account access, and I will not claim deployment or output parity that has not been tested.

## Named cash event

A qualified buyer confirms scope and funds one **$195 OpenAI Assistants API Sunset Migration Sprint**.
