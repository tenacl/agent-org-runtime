from __future__ import annotations

from .experience import ExperienceStore
from .models import PromotionDecision
from .registry import AgentRegistry


class PromotionPolicy:
    def __init__(self, registry: AgentRegistry, experience_store: ExperienceStore):
        self.registry = registry
        self.experience_store = experience_store

    def evaluate(self, agent_id: str) -> PromotionDecision:
        card = self.registry.get(agent_id)
        criteria = card.promotion
        summary = self.experience_store.summarize(agent_id)
        blockers: list[str] = []

        if summary.completed_tasks < criteria.min_completed_tasks:
            blockers.append(f"completed_tasks={summary.completed_tasks} < {criteria.min_completed_tasks}")
        if summary.success_rate < criteria.min_success_rate:
            blockers.append(f"success_rate={summary.success_rate:.2f} < {criteria.min_success_rate:.2f}")
        if summary.policy_violations > criteria.max_policy_violations:
            blockers.append(f"policy_violations={summary.policy_violations}")
        if summary.avg_revision_loops > criteria.max_avg_revision_loops:
            blockers.append(f"avg_revision_loops={summary.avg_revision_loops:.2f} > {criteria.max_avg_revision_loops:.2f}")

        evidence = (
            f"completed_tasks={summary.completed_tasks}, "
            f"success_rate={summary.success_rate:.2f}, "
            f"policy_violations={summary.policy_violations}, "
            f"avg_revision_loops={summary.avg_revision_loops:.2f}, "
            f"avg_verifier_score={summary.avg_verifier_score:.2f}"
        )
        return PromotionDecision(
            agent_id=agent_id,
            approved=not blockers,
            from_level=card.level,
            to_level=criteria.target_level,
            evidence_summary=evidence,
            blockers=blockers,
        )
