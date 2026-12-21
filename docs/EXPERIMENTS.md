# Experiment guide

All current results are `LOCAL_EXECUTION` over synthetic scenarios with simulated platform boundaries. Hosted status is `not_run` for every experiment. Read `reports/local-latest.json` for the machine-generated observations and exact claim boundaries.

## VN-01 — At-least-once ingestion and idempotency

**Hypothesis.** A stable idempotency key and atomic inbox/effect transaction suppress duplicate local effects, but they do not make an arbitrary external effect exactly-once.

**Adverse cases.** One hundred duplicate deliveries in tests, distinct keys, retry exhaustion, dead lettering, and a crash after an external effect but before its receipt.

**Observed design consequence.** Queue selection cannot be separated from consumer transaction design. A remote spike must place a fault between effect and receipt and inspect external effects, not just queue metrics.

**Falsifier.** Duplicate keys create another transactional effect, or the unsafe comparison appears safe.

## VN-02 — Lease fencing across interleaving and restart

**Hypothesis.** A monotonically increasing fencing token rejects stale workers across lease takeover and in-memory eviction.

**Adverse cases.** Active competitor, lease expiry during a modeled await, holder-name reuse, stale token after restart, and durable event sequence continuity.

**Observed design consequence.** The first implementation exposed a genuine model bug: mutations reached only the in-memory copy and vanished on restart. Explicit persistence after acquire/commit fixed it. This is a useful reminder that “durable object” vocabulary does not make model state durable.

**Falsifier.** Any stale token commits, or a committed sequence disappears after restart.

## VN-03 — Workflow retry and compensation semantics

**Hypothesis.** Memoized steps avoid repeated local work after replay; permanent errors skip retry; saga compensation runs in reverse.

**Adverse cases.** Two transient failures, host crash before a later step, permanent contract rejection, retry budget, and multiple compensations in tests.

**Observed design consequence.** Workflow state and external-effect idempotency remain separate requirements. A compensation handler is not proof that a third-party effect was undone.

**Falsifier.** Completed work repeats after replay, permanent failure retries, or compensation runs forward.

## VN-04 — OIDC claims to least-privilege capabilities

**Hypothesis.** An authorization policy can fail closed on immutable repository identity, exact workflow identity, event, ref, environment, audience, issuer, and time.

**Adverse cases.** Wrong repository ID, changed mutable repository name, missing claims, expiration, changed workflow, and attempted evidence write without the required environment.

**Observed design consequence.** A changed repository name is ignored while the immutable ID still matches; a wrong immutable ID denies. The synthetic receipt explicitly records that token signature authentication did not occur.

**Falsifier.** Any invalid or under-scoped claim set receives the requested capability.

## VN-05 — Dual git/object evidence anchoring

**Hypothesis.** A content-addressed archive plus a real git-committed root detects modification, truncation, and root substitution without storing every high-rate record in git.

**Adverse cases.** Payload modification, removed tail, incorrect count, wrong head, and canonicalization of non-finite numbers in shared tests.

**Observed design consequence.** The experiment creates a real temporary local git commit. R2 is only a simulated archive boundary. A SHA-256 root is tamper evidence relative to that root, not independent signer authentication.

**Falsifier.** Modified, truncated, or wrongly rooted evidence verifies.

## VN-06 — Scoped fail-closed verification

**Hypothesis.** A deterministic verifier can establish one narrow property while preserving evidence origin and rejecting unsupported domains.

**Adverse cases.** Model-only judgment, wrong expected value, wrong observation, unknown origin, and a `general.correctness` domain.

**Observed design consequence.** A passing synthetic arithmetic claim receives `scoped_deterministic` proof grade while retaining `synthetic` origin. No general correctness claim follows.

**Falsifier.** Unsupported or contradictory evidence is accepted.

## VN-07 — Evidence-cited memory and cold-start rehydration

**Hypothesis.** Additive cited events can rehydrate belief status and demote stale calibration after instrument changes and retraction.

**Adverse cases.** Cold-start JSONL reload, instrument-era change, calibration retraction, missing citations, duplicate IDs, and hash-chain tampering.

**Observed design consequence.** When an old belief is both retracted and from an old era, the current model reports retraction first; the test was corrected to stop assuming mutually exclusive causes. Both conditions remain visible in the event history.

**Falsifier.** Stale/retracted calibration stays active or cold rehydration changes the verdict.

## VN-08 — Bounded observation with explicit UNMEASURED state

**Hypothesis.** Page/cap receipts and write-last output preserve coverage truth and prior good data under failures.

**Adverse cases.** Cap reached before all pages, complete bounded inventory, rate limit, authorization, transient, and permanent failures.

**Observed design consequence.** A capped result is incomplete and unprobed entries are `UNMEASURED`. Every failure category aborts before replacing output. Real GitHub behavior remains unmeasured.

**Falsifier.** A cap claims completeness, an unprobed item becomes measured, or failure replaces prior output.

## VN-09 — Hard-constrained value-of-computation routing

**Hypothesis.** Hard constraints can precede value optimization while retaining complete behavior propensities and deterministic replay inputs.

**Adverse cases.** Over-budget, missing verifier, stale evidence, no feasible plan, all random draws across a small grid, and high-risk exploration.

**Observed design consequence.** Infeasible plans receive rejection reasons; feasible alternatives receive propensities summing to one; high-risk context forces greedy selection. Expected values and risks are synthetic and uncalibrated.

**Falsifier.** An infeasible plan wins, a feasible action lacks propensity, probabilities do not sum to one, or high-risk exploration is nonzero.

## Adding a new idea

Create a new independent module rather than extending a nearby experiment until the new idea shares exactly the same hypothesis. Add its tests, register it in `lab/runner.py`, update the experiment table, and state its remote boundary.

A new idea may contradict an existing one. That is desirable. Do not resolve the contradiction by editing the older hypothesis; record which observation distinguishes them and let a later ADR carry a justified decision.
