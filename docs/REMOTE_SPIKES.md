# Remote spikes

Nothing on this page has run. These are proposed observations, not deployment instructions already authorized by the repository request.

A spike becomes executable only after its concrete resources, permissions, cost/log envelope, and rollback path are approved. Authentication, permission, entitlement, schema, retention, rate-limit, and application failures must remain separate result categories.

## RS-00 — GitHub-hosted laboratory run

**Question:** Do the exact documented commands pass on a clean GitHub-hosted runner without local state?

**Resources:** GitHub Actions only; `contents: read`; no Cloudflare credentials and no repository writes.

**Receipt:** workflow run ID, commit SHA, runner image, Python version, step results, and a clean tracked-tree check.

**Success:** all tests, all nine probes, and workspace validation pass from the committed source.

**Boundary:** this establishes hosted repeatability only. It is not a Cloudflare result or production readiness signal.

## RS-01 — Real GitHub OIDC claim policy

**Question:** Which exact claims are available to the intended workflow, and can a Cloudflare verifier enforce immutable repository/workflow/environment capabilities?

**Proposed resources:** one minimal verifier Worker, one GitHub environment, short-lived OIDC exchange, no model access and no broad vault.

**Cases:** valid main workflow, wrong audience, wrong repository ID, wrong event/ref, missing environment, changed workflow SHA, expired token, and preview-like context if applicable.

**Receipt:** redacted claim keys and policy decision, deployed revision, workflow run ID, and verification logs without token values.

**Success:** positive cases receive only their named capability; every negative case denies for the expected category.

## RS-02 — Durable Object fencing under real interleaving

**Question:** Can a per-run Durable Object preserve fencing and event sequences when a holder stalls across non-storage I/O, its lease expires, and another holder takes over?

**Proposed resources:** one isolated Durable Object namespace and one test Worker.

**Cases:** delayed holder, holder-name reuse, forced eviction/restart where practically testable, duplicate completion, expired commit, and concurrent acquire.

**Receipt:** deployment/version ID, run ID, token/generation transitions, storage readback, and rejected stale-write receipts.

**Success:** no stale mutation; committed events and fencing tokens survive rehydration; duplicates do not create new transitions.

## RS-03 — Queue duplicate and crash boundary

**Question:** Does the proposed consumer preserve one logical effect under real redelivery, and where does an external-effect crash duplicate work?

**Proposed resources:** one test Queue, producer/consumer Workers, one coordinated inbox, and an explicitly synthetic external receiver.

**Cases:** duplicate delivery, poison message, retry exhaustion, dead-letter handling, crash before effect, between effect and receipt, and after receipt.

**Receipt:** delivery IDs, stable idempotency keys, attempts, effect count, dead-letter record, and consumer logs.

**Success:** transactional effects remain single; the non-transactional external comparison exposes its actual duplicate behavior rather than claiming exactly-once.

## RS-04 — Workflow failure and compensation

**Question:** Do real Workflow steps replay and compensate with the acceptance and idempotency semantics required by VERA?

**Proposed resources:** one test Workflow and minimal Workers/resources needed by its steps.

**Cases:** transient retry, `NonRetryableError`, durable sleep, crash/replay, retry exhaustion, compensation failure, cancellation, and duplicate completion.

**Receipt:** instance ID, source/deployment version, step attempts, timestamps, compensation order, final state, and external-effect receipts.

**Success:** no completed local step repeats unexpectedly; permanent errors do not retry; compensation order and incomplete compensation are explicit.

## RS-05 — R2-plus-git evidence root reconciliation

**Question:** Can object evidence and git roots recover from partial writes without claiming cross-service atomicity?

**Proposed resources:** one private test R2 bucket and a dedicated non-production git branch/path.

**Cases:** object without root, root without object, duplicate root, truncated archive, substituted object, stale root, retry after partial failure, and cleanup.

**Receipt:** object hashes, root commit SHA, readback results, reconciliation transition, and detected failure category.

**Success:** every partial state is detectable and recoverable; verification pins the expected root rather than authenticating an embedded key.

## RS-06 — Dynamic Worker verifier isolation

**Question:** Can a generated verifier perform its narrow contract while outbound network and undeclared capabilities are denied?

**Proposed resources:** one isolated Worker Loader/Dynamic Worker test path with fixed synthetic verifier modules.

**Cases:** allowed deterministic computation, attempted direct egress, attempted gateway egress without grant, infinite loop, memory pressure, oversized result, invalid module, and unsupported API.

**Receipt:** loader/compatibility version, capability configuration, blocked-operation result, resource termination, and verifier output hash.

**Success:** allowed computation completes; every undeclared capability fails closed. Any unstable/deprecated API is recorded as a compatibility risk rather than patched over silently.

## RS-07 — Sandbox/container comparison

**Question:** Does stronger toolchain compatibility justify its startup, cost, and operational complexity relative to Dynamic Workers?

**Proposed resources:** the smallest current supported sandbox/container test deployment, only after current API/deprecation and Workers Builds behavior are revalidated.

**Cases:** the same verifier contract and attack cases as RS-06 plus required Linux tooling, cold start, deployment update, and cleanup.

**Receipt:** exact SDK/API versions, image/source identity, startup and execution measurements, isolation results, deployment path, and operation counts.

**Success:** a measured compatibility advantage with acceptable isolation and operations. A feature checklist alone is not success.

## RS-08 — K2 versus Queues consumer semantics

**Question:** Does VERA Native actually need independent replayable subscriptions, or only buffered at-least-once work?

**Proposed resources:** minimal K2 and Queue test paths only if available and entitled.

**Cases:** two independent consumers, replay from a known position, duplicate delivery, retention boundary, consumer lag, poison event, and deletion/cleanup.

**Receipt:** event IDs, subscription/consumer positions, replayed counts, retention result, entitlement errors, and cost/operation envelope.

**Success:** a real multi-consumer replay requirement is demonstrated and satisfied. Otherwise the added event-fabric candidate should be demoted.

## RS-09 — Workers Builds versus Actions deployment

**Question:** Which build path gives immutable source-to-deployment receipts and safe previews with the least credential exposure?

**Proposed resources:** a deliberately trivial non-production Worker, direct GitHub connection or Actions path as approved, and no production routes.

**Cases:** push build, pull-request preview, failed build, rollback, immutable revision, environment approval, and container-specific update behavior if relevant.

**Receipt:** build ID, source SHA, deployment/version ID, preview/deployed context, check result, and rollback result.

**Success:** source-to-deployment provenance is inspectable; no long-lived deploy secret is introduced unnecessarily; preview cannot claim production identity.

## Hosted report requirements

A future hosted report must use a different evidence scope from `local-latest.json`. It must not overwrite the local report or flip a global Boolean without identifying the exact run. Store hosted receipts as separate, append-only records with source revision, platform, run/deployment identifiers, and redacted raw evidence locations where appropriate.
