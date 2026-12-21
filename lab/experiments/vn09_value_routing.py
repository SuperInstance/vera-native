"""VN-09: value-of-computation routing only after hard feasibility checks."""

from __future__ import annotations

from dataclasses import dataclass

from lab.result import ExperimentResult


class NoFeasiblePlan(RuntimeError):
    pass


@dataclass(frozen=True)
class Plan:
    plan_id: str
    expected_value: float
    expected_cost: float
    worst_case_cost: float
    risk: float
    capabilities: frozenset[str]
    evidence_fresh: bool = True

    @property
    def score(self) -> float:
        return self.expected_value - self.expected_cost


@dataclass(frozen=True)
class Choice:
    plan_id: str
    effective_epsilon: float
    propensities: dict[str, float]
    rejections: dict[str, tuple[str, ...]]


def select(
    plans: list[Plan],
    *,
    budget: float,
    max_risk: float,
    required: frozenset[str],
    requested_epsilon: float,
    random_draw: float,
    high_risk_context: bool,
) -> Choice:
    if not 0 <= requested_epsilon <= 1 or not 0 <= random_draw <= 1:
        raise ValueError("probabilities must be in [0, 1]")
    feasible: list[Plan] = []
    rejections: dict[str, tuple[str, ...]] = {}
    for plan in plans:
        reasons: list[str] = []
        if plan.worst_case_cost > budget:
            reasons.append("hard_budget")
        if plan.risk > max_risk:
            reasons.append("hard_risk")
        if not required.issubset(plan.capabilities):
            reasons.append("missing_capability")
        if not plan.evidence_fresh:
            reasons.append("stale_evidence")
        if reasons:
            rejections[plan.plan_id] = tuple(reasons)
        else:
            feasible.append(plan)
    if not feasible:
        raise NoFeasiblePlan("no plan satisfies every hard constraint")

    ranked = sorted(feasible, key=lambda plan: (-plan.score, plan.plan_id))
    epsilon = 0.0 if high_risk_context else requested_epsilon
    count = len(ranked)
    propensities = {
        plan.plan_id: (1 - epsilon + epsilon / count if index == 0 else epsilon / count)
        for index, plan in enumerate(ranked)
    }
    selected = ranked[1] if count > 1 and random_draw < epsilon else ranked[0]
    return Choice(selected.plan_id, epsilon, propensities, rejections)


def run() -> ExperimentResult:
    plans = [
        Plan("cheap", 0.65, 0.10, 0.2, 0.05, frozenset({"verify"})),
        Plan("valuable", 0.95, 0.30, 0.5, 0.08, frozenset({"verify"})),
        Plan("over-budget", 1.0, 0.1, 2.0, 0.01, frozenset({"verify"})),
        Plan("no-verifier", 1.0, 0.1, 0.2, 0.01, frozenset()),
        Plan("stale", 1.0, 0.1, 0.2, 0.01, frozenset({"verify"}), evidence_fresh=False),
    ]
    kwargs = dict(
        budget=1.0,
        max_risk=0.1,
        required=frozenset({"verify"}),
        random_draw=0.1,
    )
    explored = select(plans, requested_epsilon=0.2, high_risk_context=False, **kwargs)
    high_risk = select(plans, requested_epsilon=0.2, high_risk_context=True, **kwargs)
    no_feasible = False
    try:
        select(plans, requested_epsilon=0, high_risk_context=False, **{**kwargs, "budget": 0.1})
    except NoFeasiblePlan:
        no_feasible = True

    assert explored.plan_id == "cheap"  # deterministic exploration among feasible plans
    assert high_risk.plan_id == "valuable" and high_risk.effective_epsilon == 0
    assert set(explored.rejections) == {"over-budget", "no-verifier", "stale"}
    assert abs(sum(explored.propensities.values()) - 1.0) < 1e-12
    assert no_feasible

    return ExperimentResult(
        experiment_id="VN-09",
        title="Hard-constrained value-of-computation routing",
        axes=("routing_policy", "behavior_replay"),
        hypothesis=(
            "Feasibility can precede expected-value optimization, with complete behavior "
            "propensities and forced greedy selection in a high-risk context."
        ),
        falsifier=(
            "An infeasible plan is selected, propensities omit a feasible action or do "
            "not sum to one, or high-risk exploration remains nonzero."
        ),
        observations={
            "exploratory_choice": explored.plan_id,
            "high_risk_choice": high_risk.plan_id,
            "high_risk_epsilon": high_risk.effective_epsilon,
            "rejections": {key: list(value) for key, value in explored.rejections.items()},
            "propensity_sum": sum(explored.propensities.values()),
            "no_feasible_plan_fails_closed": no_feasible,
        },
        simulated=("Plan offers, expected values, costs, risk estimates, and random draw."),
        not_proven=(
            "Calibration of cost/value/risk, hosted model prices, exploration safety "
            "outside the model, and cross-instrument statistical comparability.",
        ),
        details={"propensities": explored.propensities},
    )
