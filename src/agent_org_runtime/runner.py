from __future__ import annotations

from uuid import uuid4

from .experience import ExperienceStore
from .model_adapter import LocalModelAdapter, ModelAdapter
from .models import AgentCard, TaskRunResult
from .registry import AgentRegistry


class AgentRunner:
    """Minimal task runner for an Agent Card.

    This is intentionally not a full LLM harness yet. It converts the Agent Card
    into a role-bound prompt, creates a deterministic first-pass output, and
    records the task result into ExperienceStore. The next layer can replace
    `_execute_locally` with a real Model Adapter without changing the CLI shape.
    """

    def __init__(
        self,
        registry: AgentRegistry,
        experience_store: ExperienceStore,
        model_adapter: ModelAdapter | None = None,
    ):
        self.registry = registry
        self.experience_store = experience_store
        self.model_adapter = model_adapter or LocalModelAdapter()

    def run_task(self, agent_id: str, task: str, task_id: str | None = None) -> TaskRunResult:
        card = self.registry.get(agent_id)
        task_id = task_id or f"task-{uuid4().hex[:12]}"
        prompt = self.build_prompt(card, task)
        model_response = self.model_adapter.generate(prompt)
        result = TaskRunResult(
            agent_id=agent_id,
            task_id=task_id,
            task=task,
            prompt=prompt,
            output=model_response.text,
            success=True,
            verifier_score=0.8,
            revision_loops=0,
            policy_violations=0,
            model_provider=model_response.provider,
            model_name=model_response.model,
        )
        self.experience_store.record_result(
            agent_id=result.agent_id,
            task_id=result.task_id,
            success=result.success,
            verifier_score=result.verifier_score,
            revision_loops=result.revision_loops,
            policy_violations=result.policy_violations,
        )
        return result

    @staticmethod
    def build_prompt(card: AgentCard, task: str) -> str:
        responsibilities = "\n".join(f"- {item}" for item in card.responsibilities)
        tools = ", ".join(card.tools) if card.tools else "none"
        permissions = (
            f"can_write_files={card.permissions.can_write_files}, "
            f"can_create_agents={card.permissions.can_create_agents}, "
            f"can_call_external_apis={card.permissions.can_call_external_apis}"
        )
        return (
            f"You are {card.name} ({card.id}).\n"
            f"Level: {card.level}\n"
            f"Mission: {card.mission}\n"
            f"Responsibilities:\n{responsibilities}\n"
            f"Allowed tools: {tools}\n"
            f"Permissions: {permissions}\n"
            "Rules:\n"
            "- Stay inside the listed responsibilities.\n"
            "- Label unknowns instead of guessing.\n"
            "- Prefer primary sources when research is required.\n"
            f"Task: {task}"
        )
