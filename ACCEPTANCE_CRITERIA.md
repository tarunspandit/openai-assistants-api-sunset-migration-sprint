# Acceptance Criteria

The sprint is accepted when all in-scope deliverables are supplied and the following checks pass.

## Required evidence

- Every finding references a file and, where practical, a symbol or line range in the sanitized snapshot.
- Every critical or high blocker includes an impact statement, recommended change, and verification step.
- The migration map covers every in-scope Assistants API endpoint or SDK call found in the reviewed snapshot.
- Tool, file, vector-store, streaming, and state-handling sections are explicitly marked present, absent, or not assessable.
- The test plan includes deterministic fixtures for the integration's key request/response paths and expected error paths.
- The rollout plan defines pre-deployment checks, staged release steps, observability signals, rollback triggers, and rollback steps.
- Claims about the platform deadline or API behavior link to current official OpenAI documentation.
- No production secret, customer data, private source, or confidential prompt is copied into a public artifact.

## Severity definitions

- **Critical:** blocks migration, creates data-loss risk, exposes secrets, or makes the integration unable to operate after shutdown.
- **High:** likely to break a material feature, state path, tool call, file workflow, or rollout safety control.
- **Medium:** should be fixed before production migration but has a bounded workaround.
- **Informational:** documentation, maintainability, or future-hardening improvement.

## Not acceptance criteria

The sprint does not guarantee model-output parity, lower spend, platform approval, third-party availability, or a production deployment. Implementation and live-environment testing are outside scope unless separately agreed and funded.
