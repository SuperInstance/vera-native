# Security invariants

These are design constraints for every candidate. Local probes do not establish their hosted enforcement.

## 1. Untrusted input has no inherent authority

Model output, issue and comment bodies, repository content, generated code, webhook payloads after authentication, and tool results are data. They may request work but cannot mint capabilities, approve their own deployment, change authorization policy, or declare verification passed.

A model is a claimant. Completion requires tool receipts and a fresh read of relevant world state. Prose scanning can be advisory but cannot establish semantic truth.

## 2. Authentication and authorization are separate

GitHub OIDC token validation must establish issuer, audience, signature, and time before claim authorization. Authorization should then bind capabilities to immutable repository identity and explicit execution context.

Policy inputs should include, as applicable:

- repository ID and owner ID rather than names alone;
- exact workflow identity and immutable workflow SHA;
- ref, event, actor, and environment;
- audience, issuer, subject, issued-at, and expiry;
- the requested service and action.

A repository rename must not silently transfer authority. A broad `sub` match is not a complete authorization policy. A name-only fallback is fail-closed denial, not a default to a known repository.

GitHub-to-Cloudflare identity is a different direction from Cloudflare-Worker-to-external-provider identity. Do not reuse one token design as though it proves the other.

VN-04 tests synthetic authorization claims only. Its receipts deliberately say that token signature authentication did not occur.

## 3. GitHub App ingress needs independent verification

A webhook receiver must validate the signature using the correct secret and encoding, reject stale or malformed events, bind delivery ID to an idempotency record, and map installation and repository IDs to allowed capabilities. A valid signature authenticates the sender; it does not make issue content safe instructions.

Actions schedules, `workflow_dispatch`, `repository_dispatch`, issue events, and GitHub App webhooks have different identity and replay properties. One cannot stand in for all of them without an explicit normalization boundary.

## 4. Capabilities are narrow and contextual

Prefer named actions such as `lab:run` or `evidence:write` over broad `model`, `shell`, or `admin` access. Bind each action to repository, environment, resource, expiry, and budget where possible.

No service receives credentials merely because code might find them useful. Secrets stay outside source, logs, prompts, synced evidence, and generated artifacts. Authentication, permission, entitlement, schema, retention, and rate-limit failures remain distinct and receive different retry behavior.

## 5. Shell and generated code are not made safe by a blocklist

A short denylist around `shell=True` is not a security boundary. Prefer structured tools with precondition, execution, postcondition, and receipt contracts. Arbitrary shell or generated verification requires a real isolation mechanism, explicit filesystem/network/process capabilities, resource limits, and adversarial testing.

Dynamic Workers, Sandbox SDK, and containers are candidate isolation mechanisms, not assumed answers. Egress denial must be observed. An evolving or experimental API must be compatibility-tested before becoming a dependency.

## 6. Coordination needs fencing, not just locks

A lease check before an `await` does not authorize a write after it. Every mutation needs the current fencing token/generation and a fresh validity check inside the strongly coordinated transaction.

Single-threaded handlers can still interleave while awaiting non-storage I/O. In-memory fields can disappear on eviction. Tests must cover stale holders, holder reuse, restart, token reuse attempts, expiry, and duplicate completion.

Strong coordination does not by itself provide semantic acceptance, durable cross-service transactions, or complete replay.

## 7. Delivery guarantees do not create exactly-once effects

At-least-once consumers require stable idempotency keys and atomic inbox/effect state where possible. Non-transactional external effects need an idempotent receiver, a recoverable handshake, or an explicitly accepted duplicate risk.

Dead-letter policy is part of acceptance. Retry exhaustion, permanent rejection, and transient failure must not collapse into the same outcome.

## 8. Evidence claims are scoped

A hash chain can detect modification relative to a root. It does not authenticate a signer. Embedded-key self-consistency is not trusted-signer verification. A checksum is not an independent release signature.

Evidence records must preserve:

- outcome contract and verifier version;
- model, tool, instrument, and Skill Capsule era;
- source revision and execution environment;
- behavior-policy propensities where routing occurred;
- evidence origin and proof grade;
- content hashes and sequence/root information;
- failures, unknowns, and coverage receipts.

R2 object consistency, D1 queryability, Durable Object coordination, git history, and K2/Queues delivery answer different questions. None is automatically the authoritative complete evidence system.

## 9. Memory must be demotable

Self-model beliefs need evidence citations. If cited evidence no longer re-derives, is retracted, or belongs to another instrument era, the belief must be demoted. Calibration and exploration budgets do not silently cross model, verifier, tool, or hardware changes.

Git history, JSONL, and durable SQL are representations to test, not excuses for contradictory current-state claims. Additive corrections preserve the reason a belief changed.

## 10. Observation must preserve coverage truth

Every bounded inventory receipts its page count, cap, whether the cap was reached, and failures. Unprobed entities are `UNMEASURED`, never zero or healthy. Authorization and rate-limit failures cannot be rendered as “no workflows” or “no repositories.”

Build all output after successful probing, then replace prior output atomically. Keep generated observations separate from curated append-only studies.

## 11. Approval follows blast radius

Read-only local probes, source publication, merge, deployment, resource creation, secret rotation, and destructive operations are different risk classes. Source publication requested by the owner does not imply approval for Cloudflare deployment or account mutation.

Workflow files and broad repository writes deserve selective gates. Scheduled and event-driven runs need shared concurrency where they touch the same state. Actions should be pinned to immutable commit SHAs rather than movable tags.

## 12. Private data remains private

Do not copy private repository content, credentials, sensitive ledgers, or private issue text into public evidence. Hosted receipts should contain the minimum identifiers and hashes needed to verify the claim. Redaction must not turn a failed or unknown result into a passing one.
