# Synthetic Sample Report

This sample demonstrates the delivery format. It is not based on a buyer's code and does not claim that every Assistants API integration has these findings.

## Executive summary

The synthetic integration creates one Assistant at startup, creates a Thread per browser session, appends Messages, starts Runs, polls until completion, and exposes one function tool. Migration risk is concentrated in state ownership, polling behavior, and tool-output continuation.

## Example migration map

| Current pattern | Target design to evaluate | Verification |
| --- | --- | --- |
| Persist `assistant_id` in environment configuration | Move stable instructions and tool definitions into application configuration or reusable prompt/versioning strategy | Snapshot instructions and tool schemas; compare expected behavior with deterministic fixtures |
| Create a Thread per browser session | Use Responses with explicit input history, `previous_response_id`, or Conversations according to retention and application-state requirements | Test new session, resumed session, expiration, deletion, and cross-user isolation |
| Poll a Run until terminal state | Use Responses lifecycle or streaming events appropriate to the integration | Exercise success, tool call, timeout, cancellation, and API error fixtures |
| Submit tool outputs to a Run | Continue the Responses tool-call flow with validated tool outputs | Verify schema validation, unknown tool rejection, duplicate output handling, and retry behavior |

## Example blockers

### High — state ownership is implicit

**Synthetic evidence:** `src/chat/session.ts` stores only a thread identifier in a browser cookie and does not bind it to an authenticated application user.

**Impact:** a direct migration could preserve an unsafe state model or accidentally expose one user's conversation to another.

**Recommendation:** define the application-owned session key, server-side ownership check, retention rule, and deletion path before selecting a Responses/Conversations state strategy.

**Verification:** deterministic tests for new, resumed, expired, deleted, and cross-user sessions.

### Medium — polling has no bounded timeout

**Synthetic evidence:** `src/openai/waitForRun.ts` polls indefinitely on non-terminal status.

**Impact:** requests may hang or consume workers during degraded service.

**Recommendation:** add an explicit deadline, cancellation path, retry budget, and observable terminal error.

**Verification:** fixtures for completion, timeout, cancellation, rate limit, and malformed response.

## Rollout stop conditions

Stop or roll back if authentication isolation tests fail, tool-call completion diverges from the approved fixtures, error rates exceed the agreed threshold, or required observability is absent.
