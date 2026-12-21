# Laboratory charter

## Purpose

VERA Native exists to explore incompatible Cloudflare- and GitHub-native architectures before committing to one. The immediate product is reliable negative and positive evidence about design assumptions, not an integrated agent platform.

The laboratory succeeds when it can say which assumptions survived which observations, which candidates became less attractive, and what remains unmeasured. A polished demo that hides those boundaries is a failure.

## Non-goals at this stage

- Selecting a final orchestration, storage, agent, evidence, or memory stack.
- Porting existing VERA Rust types into TypeScript.
- Building a production control plane or autonomous repository operator.
- Claiming general agent correctness or universal verification.
- Creating Cloudflare resources without an approved concrete spike.
- Treating workflow definitions as proof that hosted CI or deployment succeeded.
- Choosing a license, public launch positioning, or compatibility promise on the owner's behalf.

## Independence rule

Each experiment owns its domain model. Experiments must not import one another. Shared code is limited to deterministic serialization, result reporting, and test/runner infrastructure.

A proposed shared execution, evidence, or storage abstraction is itself a new hypothesis. It needs consumers with genuinely different requirements and regression evidence showing that the abstraction does not erase those differences.

## Evidence vocabulary

| Label | Meaning |
|---|---|
| `SYNTHETIC` | Inputs and expected conditions were constructed for the probe. |
| `SIMULATED` | A service, scheduler, failure, or platform boundary was modeled locally. |
| `LOCAL_EXECUTION` | Code actually ran and its assertions were checked locally. |
| `MODEL_JUDGED` | A model supplied an evaluation; this is not deterministic proof. |
| `REPLAYED` | A recorded decision or execution was recomputed under stated conditions. |
| `HOSTED_OBSERVED` | A specific GitHub or Cloudflare run produced an inspectable receipt. |
| `PHYSICALLY_OBSERVED` | A real external or hardware effect was measured, not inferred from software status. |
| `UNMEASURED` | No adequate observation exists. This is not zero, false, empty, or healthy. |

Proof grade and evidence origin are separate axes. A deterministic recomputation over synthetic data may have a narrow deterministic proof grade while retaining a synthetic origin. A hosted green check does not prove physical effects or semantic intent.

## Experiment contract

Every experiment must declare:

1. a stable ID and descriptive title;
2. the design axes under test;
3. a falsifiable hypothesis;
4. the observation that would refute it;
5. executable scenarios, including adverse or unsafe comparisons where useful;
6. the observations produced;
7. simulated boundaries;
8. explicit `not_proven` claims;
9. the next hosted or physical observation, if one is needed.

A failing experiment is useful evidence and must remain visible. Do not weaken an assertion merely to obtain a green suite. Fix a defective model, narrow the claim, or record the falsification.

## Minimum adverse cases

Where relevant, a probe should include:

- duplicate and out-of-order delivery;
- crash before and after an effect or receipt;
- stale holder and stale fencing token;
- process restart and cold rehydration;
- transient, permanent, authorization, rate-limit, and entitlement failures;
- truncation, tampering, substitution, and stale evidence;
- incomplete pages and empty-but-unmeasured coverage;
- missing claims, wrong audience, wrong immutable identity, and privilege escalation;
- unsupported domains and unknown evidence origins;
- instrument, model, verifier, or tool changes.

Not every experiment needs every case, but omissions must be deliberate rather than invisible.

## Graduation from local probe to hosted spike

A hosted spike requires:

- a question that local execution cannot answer;
- named account/repository resources and their blast radius;
- least-privilege credentials and an explicit identity direction;
- a rollback or cleanup plan;
- a cost and log-retention envelope;
- success and failure receipts;
- user approval for resource creation, deployment, rotation, or policy changes.

The hosted result must identify the repository, workflow or deployment, immutable source revision where available, time, resource IDs, and observed responses. Do not expose tokens or private payloads.

## Graduation to an architecture decision

An ADR is justified only when:

- at least two credible candidates were compared on the same requirement;
- decisive behavior was observed rather than inferred from feature marketing;
- security, replay, failure, cost, and operability consequences are explicit;
- evidence origins and unresolved assumptions are recorded;
- migration and rollback are plausible;
- the decision is narrower than the evidence supports no broader claim.

One attractive prototype is not a decision. Local tests alone may eliminate an implementation bug but rarely establish a hosted architecture.

## Human and autonomous boundaries

Risk-tiered approval is part of the architecture, not an optional wrapper:

- read-only local experiments may run autonomously;
- repository publication follows the owner's explicit repository request;
- merges, branch deletion, destructive issue operations, deployments, resource changes, secret rotation, and security-policy changes require their applicable approval boundary;
- issue text and model output cannot grant themselves elevated privileges;
- a workflow's ability to write does not imply authority to perform every write.

## Corrections and history

Prefer additive corrections. Preserve failed hypotheses, superseded calibrations, and their receipts. A concise current-state pointer may replace duplicated prose, but it must link to the historical record rather than silently rewriting it.

## Stop conditions

Pause and narrow the work if:

- a probe needs credentials or resources that have not been approved;
- the only way to make a claim is to erase evidence origin or failure category;
- two experiments are being forced through a shared abstraction before either works independently;
- a security control exists only as prose but is being presented as enforced;
- a “complete” result depends on unmeasured coverage;
- the architecture is being selected because it is familiar rather than because alternatives were tested.
