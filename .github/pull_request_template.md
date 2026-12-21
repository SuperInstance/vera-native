# Laboratory change

## Hypothesis and falsifier

<!-- Name the idea under test and the observation that would refute it. -->

## Observed evidence

<!-- Link exact local or hosted receipts. Identify source revision and evidence origin. -->

## Simulated and unproven boundaries

<!-- A green check is not a deployment, signature, isolation proof, or physical observation. -->

## Alternatives affected

<!-- Which candidates are strengthened, weakened, eliminated, or still indistinguishable? -->

## Checklist

- [ ] No architecture is presented as selected without a scoped ADR.
- [ ] Experiments remain independent; no premature product core was introduced.
- [ ] Adverse cases and failure categories are covered or explicitly deferred.
- [ ] `UNMEASURED` is not rendered as zero, empty, false, or healthy.
- [ ] No credentials, private payloads, production keys, or sensitive ledgers are included.
- [ ] No Cloudflare resource mutation or deployment is claimed without an observed receipt.
- [ ] `python3 -m unittest discover -s tests -v` passed.
- [ ] `python3 -m lab --report reports/local-latest.json` passed when results changed.
- [ ] `python3 scripts/check_workspace.py` passed.
