# Research synthesis

## Scope and method

This is a pinned reading set, not a claim of exhaustive organization inventory. Repositories were read as concrete implementations and operating documents, then compared with current official GitHub and Cloudflare documentation. The synthesis separates observed mechanisms from design interpretation.

The initial repository reading was pinned to:

| Repository | Commit | Reading focus |
|---|---|---|
| `SuperInstance/quilt-atlas` | `2dda125499db7dabdc4c2aa445fd528ccbe0d827` | Atlas builder, engineering notes, regeneration workflow. |
| `purplepincher/zero` | `ec782394a3a878eb479e775ec3a8978296862e1b` | Agent loop, harness, workflows, vault, memory, plugins, clones, tripartite agency. |
| `purplepincher/deckboss` | `9e608651c22f51b715c2a0a189cf0da0320b09e6` | Construction path, storage seam, additive sync corrections, R2 adapter. |
| `purplepincher/constraint-theory-distributed` | `77f602ea6dda71450d758347c25321a591075dd5` | Scope and the role of speculative theory. |
| `purplepincher/purplepincher-landing` | `cf34dbfa55357d6371eff68538f2bc5c9901a57e` | Worker/WASM precedent, asset inlining, explicit test limitations. |
| `purplepincher/deckboss-net-landing` | `4a9e0576fc624bd43231fa752bd812b72e7ba41e` | Public-facing scope and deployment presentation. |
| `purplepincher/purplepincher` | `6d65bfff62e45b04ba9204847ec4b01fe6819276` | Graduation, vision, ActiveLog, repo-native-agent recommendations. |
| `purplepincher/capitaine-family-worker` | `34c4080f2cf7c3831a35ef2ae2082e954a8d1f86` | Worker implementation precedent. |
| `purplepincher/family-styles` | `40b6c13d06335a12d3299bace3adb1e01fa720aa` | CSP and hermetic front-end packaging. |

A later organization listing can change. No unprobed repository is treated as absent, inactive, or irrelevant.

## What `zero` contributes

### Observed mechanisms

- The repository is treated as the agent's body and operating world.
- Issues and comments provide task and communication ingress.
- Branches represent explorations, commits represent work, and git history supplies rewindable memory.
- Scheduled and event-driven Actions provide wakeups.
- GitHub OIDC is used to request externally held model/API capabilities without placing those secrets in source.
- Tool contracts have precondition, execution, and optional postcondition phases.
- The harness records tool events, checks evidence-scoped claims, hashes selected writes, and distinguishes failure verdicts.
- `MEMORY.md` is a digest rather than the complete history; corrections are additive.
- Plugins are small named service handlers with explicit actions and documentation for a cold reader.
- Human, git, and hardware agency are treated as different domains rather than one undifferentiated “agent.”

### Interpretations worth testing

“Repository as world” can make intent, memory, review, and recovery unusually legible. “Shells flow down; thought stays local” suggests portable execution shells without making all cognition subordinate to one hosted agent. Precondition/execution/postcondition contracts align naturally with VERA outcome contracts and receipts.

These are not proofs that Actions should own durable execution or that git should hold high-rate evidence. Those remain independent hypotheses.

### Hazards not copied as guarantees

- Autonomous operation that does not wait for approval is unsafe as a universal policy.
- Broad shell execution protected by a short blocklist is not an untrusted-code boundary.
- Selective workflow-file protection does not make all other repository writes safe.
- A commit-everything automation path is broader than a selective commit gate.
- Scheduled and event workflows need a shared concurrency policy when they mutate the same state.
- Movable major-version Action tags do not provide immutable supply-chain identity.
- A vault allowlist description does not prove enforcement of repository ID, workflow SHA, ref, event, environment, or per-service action constraints.
- Falling back to a hard-coded repository after identity-detection failure is unacceptable for a production control plane.
- An in-memory harness ledger is not durable cross-run evidence.
- Model output and issue content remain untrusted even when their transport is authenticated.

## What `quilt-atlas` contributes

### Observed mechanisms

- Link-header pagination bounds inventory work.
- A run receipts its page count, cap, and cap-reached condition.
- Classifications carry evidence tuples rather than bare labels.
- Unprobed information is not converted to zero.
- API failure aborts before generated output replaces the prior known-good file.
- Writes are limited to the atlas repository's own generated files.
- A concurrency group prevents scheduled and manual regeneration races.
- Generated output and human-curated append-only studies have distinct roles.

### Interpretations worth testing

Coverage receipts belong in every fleet observation, not just an atlas. Write-last behavior is a general safety pattern for generated evidence and current-state views. Human-curated interpretation should not be silently overwritten by automated regeneration.

One documented subtle failure remains a useful counterexample: if a probe catches every error as an empty result, rate limiting and authorization can be misrepresented as “no workflows.” VN-08 makes failure category and output preservation explicit instead of adopting that behavior.

## What the wider Purple Pincher reading contributes

### Adoption and maturity

Real CI logs, verbatim installation/example execution, registry verification, explicit non-goals, and adversarial review matter more than badges or test counts. Speculative mathematics and ideology should remain optional rather than becoming a mandatory runtime dependency. Each repository should distinguish what works now from direction and vision.

A single current-decision pointer avoids contradictory strategy copies. Additive corrections preserve the history needed to understand why a current pointer changed.

### Sync and convergence

DeckBoss favors one construction path, wire formats at the edges, and one caller for storage adapters. Additive correction union can converge replicas without claiming that convergence establishes causal order or semantic intent. Deterministic derived views and readback verification are necessary complements.

Transient and permanent failures require different retry policies. Property-based and interleaving tests expose defects that hand-picked examples miss. An R2 adapter is a thin storage implementation, not a complete native architecture.

### Repo-native agents and memory

Useful directions include freshness/novelty receipts, failure budgets, tool pruning, instrument-era binding, evidence-cited self-models, and demotion when cited evidence no longer re-derives. Local/user-owned data and operated infrastructure must not be conflated.

ActiveLog planning favors independently shippable slices and deferring a decision until a real consumer needs it. One logical model may have multiple wire representations, but that does not justify standardizing a wire format before consumers exist.

### Worker precedents

The landing and family Worker examples demonstrate that WASM-in-Worker and hermetic build-time asset inlining are practical implementation techniques in the studied repositories. Strict CSP thinking and explicit test limitations are valuable. They do not establish suitability for arbitrary generated verifiers or durable VERA execution.

## Existing VERA invariants carried into every candidate

- Outcome contracts define scoped acceptance requirements.
- Hard feasibility precedes expected-cost or expected-value optimization.
- No feasible plan is an explicit outcome, not a reason to choose a least-bad plan.
- High-risk exploration can be forced to zero.
- Behavior-policy propensities and rejection reasons support replay.
- Verification is domain-scoped; generic correctness is not inferred.
- Proof grade and evidence origin remain separate.
- Evidence chains support recomputation, tamper evidence, and truncation detection.
- Embedded-key checkpoint self-consistency is not trusted-signer authentication.
- Lease-safe artifact residency and reversible Skill Capsules require lifecycle checks.
- Instrument, model, verifier, or tool changes can invalidate calibration and budgets.
- Synthetic, model-judged, simulated, replayed, hosted, and physically observed evidence remain distinct.

## Official platform documentation used to frame candidates

Documentation describes available mechanisms, not observed behavior in this repository. Hosted spikes must verify exact current APIs, entitlements, limits, and operational behavior.

### GitHub

- [OpenID Connect in GitHub Actions](https://docs.github.com/en/actions/concepts/security/openid-connect): identity claims and cloud federation direction.
- [Security hardening for GitHub Actions](https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions): least privilege, untrusted input, and supply-chain concerns.
- [GitHub Apps and webhooks](https://docs.github.com/en/apps/creating-github-apps/about-creating-github-apps/about-creating-github-apps): installation-scoped application ingress as an alternative to Actions-only wakeups.

Relevant claims include audience, repository, repository ID, ref, event, workflow identity/SHA, actor, and environment. Immutable owner/repository identifiers are preferable to mutable names for authorization.

### Cloudflare build and identity

- [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/): direct git connection, push builds, and preview-oriented deployment automation.
- [Workers OIDC tokens](https://developers.cloudflare.com/workers/runtime-apis/oidc/): the opposite identity direction from GitHub OIDC, with deployed/preview execution context.

Workers Builds can reduce the need to place a long-lived Cloudflare deploy credential in Actions. It does not automatically make GitHub the execution engine or provide evidence anchoring. Container deployment behavior needs its own spike rather than assuming every update follows the same path.

### Coordination, storage, and delivery

- [Durable Objects](https://developers.cloudflare.com/durable-objects/): per-object strongly consistent storage and coordination.
- [Rules of Durable Objects](https://developers.cloudflare.com/durable-objects/best-practices/rules-of-durable-objects/): handler interleaving, in-memory state, and durable-state considerations.
- [R2](https://developers.cloudflare.com/r2/): object artifacts and event/log payloads.
- [Workers KV](https://developers.cloudflare.com/kv/): eventually consistent reads, unsuitable as the sole authority for immediate lease/acceptance state.
- [D1](https://developers.cloudflare.com/d1/): relational indexes and queries, not automatically the authoritative evidence log.
- [Queues](https://developers.cloudflare.com/queues/): buffered asynchronous delivery and consumer semantics.
- [K2](https://developers.cloudflare.com/k2/): durable event-log and replay-oriented candidate, to be compared with Queues rather than treated as interchangeable.

### Durable execution, agents, and isolation

- [Workflows](https://developers.cloudflare.com/workflows/): durable steps, sleeps, retries, permanent errors, and saga-style compensation candidates.
- [Agents SDK](https://developers.cloudflare.com/agents/): Durable Object-backed agent identity, state, scheduling, and recoverable execution candidates.
- [Dynamic Workers](https://developers.cloudflare.com/workers/runtime-apis/bindings/worker-loader/): generated/untrusted Worker code with explicit outbound-access controls.
- [Sandbox SDK](https://developers.cloudflare.com/sandbox-sdk/): stronger Linux/tooling candidate whose current APIs and deprecations require a compatibility spike.

The Pi harness and Agents SDK abstractions are candidates only. Framework durability must not hide VERA's acceptance, authorization, evidence, or replay semantics.

## Research conclusion

The evidence supports a broader design space, not a stack selection. GitHub is a strong candidate for source, intent, review, approval, release, workflow identity, and long-lived human-readable history. Cloudflare is a strong candidate for authenticated ingress, durable execution, live coordination, object storage, event delivery, model access, and isolated verification.

The unresolved question is where each guarantee is anchored and how cross-boundary claims are verified. That is why the laboratory tests orchestration, coordination, evidence, memory, identity, observation, verification, and routing independently.
