from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class AgentLevel(StrEnum):
    WORKER = "worker"
    SENIOR_WORKER = "senior_worker"
    LEAD = "lead"
    ORCHESTRATOR = "orchestrator"
    ORGANIZATION_ARCHITECT = "organization_architect"


@dataclass(frozen=True)
class Permissions:
    can_write_files: bool = False
    can_create_agents: bool = False
    can_call_external_apis: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any] | None) -> "Permissions":
        data = data or {}
        return cls(
            can_write_files=bool(data.get("can_write_files", False)),
            can_create_agents=bool(data.get("can_create_agents", False)),
            can_call_external_apis=bool(data.get("can_call_external_apis", False)),
        )


@dataclass(frozen=True)
class PromotionCriteria:
    target_level: AgentLevel
    min_completed_tasks: int
    min_success_rate: float
    max_policy_violations: int
    max_avg_revision_loops: float

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PromotionCriteria":
        return cls(
            target_level=AgentLevel(data["target_level"]),
            min_completed_tasks=int(data["min_completed_tasks"]),
            min_success_rate=float(data["min_success_rate"]),
            max_policy_violations=int(data["max_policy_violations"]),
            max_avg_revision_loops=float(data["max_avg_revision_loops"]),
        )


@dataclass(frozen=True)
class AgentCard:
    id: str
    name: str
    level: AgentLevel
    mission: str
    responsibilities: list[str]
    tools: list[str]
    permissions: Permissions
    promotion: PromotionCriteria

    @property
    def responsibility_count(self) -> int:
        return len(self.responsibilities)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AgentCard":
        return cls(
            id=str(data["id"]),
            name=str(data["name"]),
            level=AgentLevel(data["level"]),
            mission=str(data["mission"]),
            responsibilities=list(data.get("responsibilities", [])),
            tools=list(data.get("tools", [])),
            permissions=Permissions.from_dict(data.get("permissions")),
            promotion=PromotionCriteria.from_dict(data["promotion"]),
        )


@dataclass(frozen=True)
class ExperienceSummary:
    completed_tasks: int
    success_rate: float
    policy_violations: int
    avg_revision_loops: float
    avg_verifier_score: float


@dataclass(frozen=True)
class PromotionDecision:
    agent_id: str
    approved: bool
    from_level: AgentLevel
    to_level: AgentLevel
    evidence_summary: str
    blockers: list[str]


@dataclass(frozen=True)
class TaskRunResult:
    agent_id: str
    task_id: str
    task: str
    prompt: str
    output: str
    success: bool
    verifier_score: float
    revision_loops: int
    policy_violations: int
    model_provider: str
    model_name: str


@dataclass(frozen=True)
class EvalCase:
    task: str
    expected_behaviors: list[str]


@dataclass(frozen=True)
class LessonPackage:
    id: str
    teacher_id: str
    student_id: str
    task: str
    failure: str
    rule: str
    eval_case: EvalCase
