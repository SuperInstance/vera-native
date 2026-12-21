# Design-space register

No row below is selected. Candidates may be combined only after their independent assumptions and boundaries have been tested. “Hybrid” is not permission to avoid deciding where authority lives.

## Candidate architectures

| Candidate | Authority and execution split | Why it might win | Main cost or risk | Evidence that would eliminate or demote it |
|---|---|---|---|---|
| A. GitHub-heartbeat-first | Actions owns schedules, event orchestration, and run loop; Cloudflare supplies narrow capabilities, artifacts, or isolated execution. | Legible source-centric operation, low new infrastructure, natural review and git memory. | Polling latency, job interruption, broad token risk, awkward high-rate state, weak cross-job coordination. | Required runs cannot meet latency/recovery needs, or coordination/evidence becomes less legible than a Cloudflare owner. |
| B. Cloudflare-Workflow-first | GitHub owns source/review/approval; Workflows owns durable run steps, sleeps, retry, and compensation. | Durable long-running work without keeping an Actions job alive. | Another run-state model, serialization constraints, external-effect atomicity, replay complexity. | Step semantics cannot preserve acceptance/idempotency, or debugging/replay is inferior to simpler candidates. |
| C. Durable-Object-per-execution | One object coordinates each contract/run, its lease, generations, state transitions, and evidence head. | Clear strong-coordination boundary and natural fencing. | Object lifecycle/placement complexity, high object counts, archive and cold-start design, possible over-centralization. | Real interleavings or migration cannot preserve fencing/replay, or operational burden exceeds benefit. |
| D. GitHub-App-plus-Queues | A Worker verifies app webhooks, normalizes events, and enqueues idempotent work; Actions is optional. | Direct event ingress, installation identity, lower polling, independent scaling. | Webhook security, replay/duplicate handling, dead letters, app installation lifecycle. | Installation/event coverage or recovery cannot meet ingress requirements without a more complex hybrid. |
| E. Dual-anchored hybrid | GitHub owns human intent, approvals, source, and signed/checksummed roots; Cloudflare owns live execution, artifacts, and high-rate evidence. | Places each responsibility near its strongest substrate and gives humans a durable anchor. | Cross-service atomicity, root freshness, reconciliation, two operational worlds. | Anchors cannot be reconciled after failures, or the root protocol adds cost without improving trust/recovery. |
| F. Durable-agent framework | Agents SDK owns durable identity, SQL state, scheduling, and recovery; VERA adds contracts and evidence. | Less bespoke lifecycle code and a native agent programming model. | Framework state may hide acceptance, authorization, replay, or migration; experimental dependencies. | Required contract semantics need bypassing the framework, or version/behavior constraints dominate. |
| G. Dynamic-Worker verifier | Generated verifier modules run as isolated Workers with explicit capabilities and controlled/no egress. | Lightweight isolate model and programmable verification close to execution. | API compatibility, resource limits, verifier provenance, insufficient Linux/tool support. | Egress or capability denial cannot be demonstrated, or required verifiers cannot run correctly. |
| H. Sandbox/container verifier | Generated or tooling-heavy verifiers run in a Linux-like sandbox/container with controlled capabilities. | Better compatibility for real project toolchains and adversarial workloads. | Startup/cost/operations, evolving APIs, deployment restrictions, larger isolation surface. | Compatibility gain is small relative to cost, or deployment/isolation requirements cannot be met. |
| I. K2-backed event fabric | A durable event log feeds independent execution, evidence, observation, and replay consumers. | Replay and multiple consumers without coupling them to one queue subscription. | Product fit/entitlement, retention, consumer offsets, idempotent projections, possible duplication with git. | Replay/consumer requirements are absent, or the service cannot provide needed retention and recovery evidence. |
| J. Thin R2/git laboratory | Cloudflare stores immutable evidence objects; git stores roots and human decisions; minimal live coordination elsewhere. | Simple, inspectable, portable, few proprietary state dependencies. | Not enough for high-rate coordination or immediate multi-writer state. | Real run requirements force complex ad hoc coordination outside a clear authority. |

## Independent design axes

A candidate on one axis must not silently select another axis.

### 1. Ingress

Options: Actions schedule/dispatch, issue/comment events, `repository_dispatch`, GitHub App webhooks, direct API calls, or a mixture.

Questions: event authenticity, installation scope, latency, replay, duplication, payload trust, and offline behavior. VN-01 and VN-08 test only selected local properties.

### 2. Wakeups and orchestration

Options: Actions jobs, Cloudflare Workflows, Durable Object alarms, Agents SDK scheduling, cron plus queue, or human-only dispatch.

Questions: durable sleep, crash recovery, replay, retries, cancellation, concurrency, and who can mutate source or production state.

### 3. Coordination authority

Options: git ref/compare-and-swap, Actions concurrency, Durable Object transaction, D1 transaction, Workflow instance state, or external coordination.

Questions: fencing across awaits, lease expiry, holder reuse, eviction, multi-writer behavior, and consistency scope. A CI concurrency group is not a per-run fencing protocol.

### 4. Evidence system

Options:

- git-only JSONL and checkpoints;
- R2 objects plus git roots;
- Durable Object log/head plus R2 archive;
- D1 index over authoritative objects/events;
- K2 event log with independent projections;
- another explicitly justified combination.

Questions: authority, tamper detection, signer authentication, truncation, retention, replay, redaction, queryability, cross-service atomicity, and recovery. VN-05 tests the narrow git-root/archive property only.

### 5. Memory and self-model

Options: git history only, event log plus git anchors, durable SQL state, digest plus rehydration, or evidence-cited hybrid.

Questions: cold start, additive corrections, semantic contradictions, evidence citations, compaction, instrument-era invalidation, and private-data boundaries. VN-07 does not compare storage performance or semantic extraction.

### 6. Verification and isolation

Options: deterministic in-process functions, Dynamic Workers, Sandbox SDK, containers, Actions-hosted verifiers, external hardware observers, or model judges for explicitly non-deterministic domains.

Questions: untrusted code, egress, resource limits, tool compatibility, proof grade, evidence origin, verifier provenance, and independent review. No local arithmetic probe selects an isolate technology.

### 7. Identity and capability mediation

Options: Actions OIDC to a Worker vault, GitHub App installation tokens, Workers Builds identity, Worker-issued OIDC to another provider, or short-lived service bindings.

Questions: immutable subject, exact workflow/ref/event/environment constraints, token lifetime, audience, rotation, per-action grants, preview versus deployed execution, and audit receipts.

### 8. Build and deployment

Options: Workers Builds from GitHub, Actions plus Wrangler, manual approved deployment, or separate paths for containers and code.

Questions: preview identity, approval environment, immutable source, rollback, secret placement, build reproducibility, and deployment receipts. A configuration file is not a hosted deployment result.

### 9. Observation and fleet discovery

Options: scheduled bounded atlas, event-driven invalidation, on-demand deep probe, human-curated studies, or a hybrid.

Questions: page/cap receipts, API error categories, generated-vs-curated writes, concurrency, and `UNMEASURED` coverage.

### 10. Routing and adaptation

Options: deterministic policy, contextual bandit, conformal risk gates, value-of-computation scoring, human selection, or no adaptation.

Questions: hard feasibility, calibrated estimates, complete propensities, high-risk exploration, replay, instrument era, and fallback. VN-09 tests policy mechanics, not statistical calibration.

## High-information experiment order

1. **Identity enforcement spike:** a policy that cannot authenticate real claims invalidates the vault boundary regardless of orchestration.
2. **Lease/fencing hosted spike:** if per-run coordination is unsafe, Durable-Object-per-run cannot be authoritative.
3. **Duplicate/crash spike:** ingress and execution need a real idempotency boundary before autonomy.
4. **Workflow replay spike:** durable steps must preserve acceptance and external-effect semantics.
5. **Evidence reconciliation spike:** dual anchoring is valuable only if roots and archives recover after partial failure.
6. **Verifier isolation spike:** egress and resource controls decide which generated-verifier candidates remain.
7. **Cold-start and lens-change spike:** memory cannot silently carry calibration across instruments.
8. **Cost/operability comparison:** compare only candidates that preserve the required invariants.

## Comparison protocol

When two candidates are compared, use the same outcome contract, event sequence, failure injection, source revision, and observation schema. Record at least:

- accepted, rejected, duplicated, stale, and lost transitions;
- recovery point and replay result;
- evidence completeness and verification scope;
- real elapsed time and hosted operation counts;
- operator steps and debugging burden;
- credentials/resources required;
- errors by category;
- explicit unknowns.

Do not compare one candidate's happy path with another candidate's adversarial path.

## Architecture graduation gate

A candidate can become “preferred for a stated slice” only if:

- it passes the same adversarial contract as its credible alternative;
- its failure behavior is observed in the target environment;
- evidence and replay survive restart and partial failure;
- its security controls are enforced in code/configuration, not only prose;
- operational and cost burdens are measured;
- the preference is reversible or has a credible migration path.

Even then, the ADR must remain scoped. Winning one slice does not make a candidate the global VERA Native architecture.
