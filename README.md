# VERA Native

VERA Native is an experimental laboratory for discovering a completely Cloudflare- and GitHub-native form of VERA. It is not a TypeScript port of the existing Rust runtime, a deployed agent, or a selected production architecture.

The question is larger than “which Cloudflare service should run VERA?” The lab investigates how intent, execution, coordination, evidence, memory, identity, and verification should be divided when GitHub and Cloudflare are primary substrates rather than integrations added afterward.

## Status and claim boundary

- **Architecture selected:** no.
- **Production runtime:** no.
- **Cloudflare resources created or deployed by this workspace:** no.
- **Hosted GitHub result represented by `reports/local-latest.json`:** no; it is a local report.
- **Current local evidence:** nine independent experiments and 33 tests pass.
- **License:** not selected by this laboratory.

The local models are useful for rejecting bad assumptions. They do not prove hosted service behavior, security isolation, durability under real failures, cost, or operational fitness. Every result names simulated boundaries and unproven claims.

## Run the laboratory

Requirements: Python 3.11 or newer and git. There are no third-party runtime or test dependencies.

```bash
git clone https://github.com/SuperInstance/vera-native.git
cd vera-native
python3 -m unittest discover -s tests -v
python3 -m lab --report reports/local-latest.json
python3 scripts/check_workspace.py
```

Run one displayed result (the runner still discovers the full registry):

```bash
python3 -m lab --experiment VN-02
python3 -m lab --list
```

The report is canonical JSON. A passing report means the local assertions completed, not that a hypothesis became universally true or that its hosted spike ran.

## Experiments

| ID | Question being tested | What the local probe establishes | What it does not establish |
|---|---|---|---|
| VN-01 | Can at-least-once ingress avoid duplicate effects? | Stable keys and an atomic inbox/effect model suppress duplicates; an external crash window can still duplicate effects. | Real Queues, D1, Durable Object, or third-party behavior. |
| VN-02 | Can workers be fenced across awaits and eviction? | Monotonic tokens reject stale holders; durable events survive the modeled restart. | Actual Durable Object timing, placement, alarms, or clock behavior. |
| VN-03 | Are retry, replay, and compensation distinguishable? | Completed steps can be memoized; permanent errors avoid retry; compensation runs backward. | Cloudflare Workflows limits, serialization, timers, or external atomicity. |
| VN-04 | Can OIDC claims map to narrow capabilities? | Immutable repository ID, workflow identity, event, ref, environment, audience, and time can fail closed in policy. | JWT authentication, real claims, a vault, or deployed enforcement. |
| VN-05 | Can git anchor evidence without holding the whole log? | A real local git commit anchors a hash chain; tampering, truncation, and root substitution are detected. | R2 retention, independent signatures, remote atomicity, or disaster recovery. |
| VN-06 | Can verification remain scoped and fail closed? | Arithmetic is reverified; model judgment and unsupported domains are rejected; evidence origin is retained. | General correctness, adversarial code isolation, or egress control. |
| VN-07 | Can memory rehydrate without carrying stale calibration? | Additive cited events reproduce demotion after cold start, instrument changes, and retraction. | Semantic belief extraction, durable SQL concurrency, or large-log compaction. |
| VN-08 | Can incomplete observation remain honest? | Caps produce receipts and `UNMEASURED`; rate limits and other failures preserve prior output. | Real GitHub pagination, rate limits, permissions, or organization visibility. |
| VN-09 | Can routing optimize only after hard feasibility? | Rejection reasons and complete propensities are recorded; high-risk exploration is forced to zero. | Calibrated value, cost, risk, or hosted exploration safety. |

See [the experiment guide](docs/EXPERIMENTS.md) for hypotheses, falsifiers, and next observations.

## Candidate architectures remain in competition

The lab deliberately keeps incompatible directions alive:

1. **GitHub-heartbeat-first:** Actions owns wakeups and orchestration; Cloudflare holds selected capabilities and artifacts.
2. **Cloudflare-Workflow-first:** GitHub owns source and review; Workflows owns durable execution.
3. **Durable-Object-per-execution:** each run or contract has one strongly coordinated object.
4. **GitHub-App-plus-Queues:** authenticated webhooks normalize ingress into idempotent work; Actions is not the only entry point.
5. **Dual-anchored hybrid:** GitHub holds human intent and roots; Cloudflare holds live execution and high-rate evidence.
6. **Durable-agent candidate:** Agents SDK lifecycle is evaluated without allowing framework state to hide acceptance or replay.
7. **Dynamic-Worker verifier:** generated verification code receives explicit capabilities and possibly no outbound access.
8. **Sandbox/container verifier:** Linux compatibility is compared with isolation, cost, startup, and deployment restrictions.
9. **Evidence alternatives:** git-only, R2-plus-git-root, Durable Object log plus archive, D1 index, and K2 multi-consumer log remain separate hypotheses.
10. **Memory alternatives:** git-only, event-log-plus-git, durable SQL self-model, and evidence-cited rehydration remain separate hypotheses.

[The design-space register](docs/DESIGN_SPACE.md) records costs, risks, required evidence, and elimination tests. No “core” package is shared by experiments; only canonicalization, result vocabulary, and the runner are shared.

## Lessons being tested, not copied

The initial research reading included:

- [`quilt-atlas`](https://github.com/SuperInstance/quilt-atlas): bounded inventory receipts, evidence-carrying classifications, write-last output, and explicit concurrency.
- [`zero`](https://github.com/purplepincher/zero): repository-as-world, issue ingress, git memory, OIDC-mediated capabilities, and tool pre/postconditions.
- Purple Pincher work on additive corrections, cold-start rehydration, instrument-era binding, verbatim adoption tests, explicit maturity, and small independently shippable slices.
- Existing VERA invariants: fail-closed routing, outcome contracts, scoped verification, evidence-origin separation, replayable behavior policies, and reversible capabilities.

It also identified hazards: broad shell permission is not a sandbox; prose checks are not semantic truth; in-memory ledgers are not durable evidence; movable action tags are not immutable supply-chain pins; and autonomy cannot erase approval boundaries. [The research synthesis](docs/RESEARCH_SYNTHESIS.md) pins the exact reading set and separates observations from interpretation.

## Repository map

```text
lab/experiments/       Independent executable probes
lab/canonical.py      Shared deterministic JSON only
lab/result.py         Shared reporting vocabulary only
lab/runner.py         Discovery, execution, and report generation
tests/                Regression, interleaving, and property-style checks
reports/              Evidence-stamped machine-readable results
schema/               Report contract
docs/                 Charter, research, candidates, security, remote spikes
docs/adr/             Empty decision space; no premature winning ADR
scripts/              Workspace validation
.github/              GitHub-native lab automation and contribution contracts
```

## Rules of play

1. Start with a hypothesis and a falsifier, not a framework.
2. Keep alternatives independent until evidence justifies a shared seam.
3. Never promote simulated, local, model-judged, replayed, hosted, or physically observed evidence into one another.
4. Treat missing coverage as `UNMEASURED`, never zero.
5. Treat model output, issue text, and generated code as untrusted input.
6. Bind identity to immutable identifiers and capabilities to explicit context.
7. Make duplicate delivery, stale workers, retries, restarts, and partial writes normal test cases.
8. Preserve prior good output when observation or verification fails.
9. Add corrections rather than rewriting the historical basis for a decision.
10. Do not create a production ADR from local green checks alone.

The full rules are in [the lab charter](docs/LAB_CHARTER.md); security boundaries are in [Security invariants](docs/SECURITY_INVARIANTS.md). Hosted work that would create resources or change an account is listed separately in [Remote spikes](docs/REMOTE_SPIKES.md) and requires explicit approval before execution.
