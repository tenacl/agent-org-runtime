from pathlib import Path

from agent_org_runtime.models import AgentLevel
from agent_org_runtime.registry import AgentRegistry
from agent_org_runtime.experience import ExperienceStore
from agent_org_runtime.promotion import PromotionPolicy
from agent_org_runtime.lesson import LessonStore
from agent_org_runtime.training import TrainingLoop
from agent_org_runtime.runner import AgentRunner
from agent_org_runtime.model_adapter import CommandModelAdapter, FakeModelAdapter, LocalModelAdapter


def test_registry_loads_agent_cards_and_keeps_narrow_responsibility(tmp_path: Path):
    agent_file = tmp_path / "research.yaml"
    agent_file.write_text(
        """
id: research-worker
name: Research Worker
level: worker
mission: Find and summarize primary sources
responsibilities:
  - source discovery
  - source summary
tools:
  - web_search
  - read_file
permissions:
  can_write_files: false
  can_create_agents: false
  can_call_external_apis: true
promotion:
  target_level: senior_worker
  min_completed_tasks: 3
  min_success_rate: 0.9
  max_policy_violations: 0
  max_avg_revision_loops: 1.0
""",
        encoding="utf-8",
    )

    registry = AgentRegistry.from_directory(tmp_path)
    card = registry.get("research-worker")

    assert card.level == AgentLevel.WORKER
    assert card.permissions.can_write_files is False
    assert card.permissions.can_create_agents is False
    assert card.promotion.target_level == AgentLevel.SENIOR_WORKER
    assert card.responsibility_count == 2


def test_promotion_policy_promotes_only_when_evidence_meets_thresholds(tmp_path: Path):
    registry = AgentRegistry.from_directory(Path("examples/agents"))
    store = ExperienceStore(tmp_path / "experience.db")
    for task_id in ["t1", "t2", "t3"]:
        store.record_result(
            agent_id="research-worker",
            task_id=task_id,
            success=True,
            verifier_score=0.95,
            revision_loops=1,
            policy_violations=0,
        )

    decision = PromotionPolicy(registry, store).evaluate("research-worker")

    assert decision.approved is True
    assert decision.from_level == AgentLevel.WORKER
    assert decision.to_level == AgentLevel.SENIOR_WORKER
    assert "success_rate=1.00" in decision.evidence_summary


def test_promotion_policy_blocks_when_policy_violations_exist(tmp_path: Path):
    registry = AgentRegistry.from_directory(Path("examples/agents"))
    store = ExperienceStore(tmp_path / "experience.db")
    store.record_result("research-worker", "t1", True, 0.95, 1, 0)
    store.record_result("research-worker", "t2", True, 0.95, 1, 1)
    store.record_result("research-worker", "t3", True, 0.95, 1, 0)

    decision = PromotionPolicy(registry, store).evaluate("research-worker")

    assert decision.approved is False
    assert "policy_violations=1" in decision.blockers


def test_training_loop_turns_failed_work_into_lesson_and_eval_case(tmp_path: Path):
    lesson_store = LessonStore(tmp_path / "lessons")
    loop = TrainingLoop(lesson_store)

    package = loop.create_lesson_from_failure(
        teacher_id="research-senior",
        student_id="research-worker",
        task="Summarize a technical article",
        failure="Used secondary commentary without checking the primary source",
        correction="Always fetch and cite the primary source before synthesis",
        rubric=["primary source cited", "claim has evidence", "unknowns are labeled"],
    )

    saved = lesson_store.load(package.id)

    assert saved.rule == "Always fetch and cite the primary source before synthesis"
    assert saved.eval_case.expected_behaviors == [
        "primary source cited",
        "claim has evidence",
        "unknowns are labeled",
    ]
    assert saved.teacher_id == "research-senior"
    assert saved.student_id == "research-worker"


def test_run_task_builds_role_bound_prompt_and_records_experience(tmp_path: Path):
    registry = AgentRegistry.from_directory(Path("examples/agents"))
    store = ExperienceStore(tmp_path / "experience.db")
    runner = AgentRunner(registry=registry, experience_store=store)

    result = runner.run_task(
        agent_id="research-worker",
        task="Find primary sources about Team Topologies",
        task_id="rt1",
    )

    assert result.agent_id == "research-worker"
    assert result.task_id == "rt1"
    assert result.success is True
    assert "Find and summarize primary sources" in result.prompt
    assert "source discovery" in result.prompt
    assert "Allowed tools: web_search, read_file" in result.prompt
    assert "can_write_files=False" in result.prompt
    assert "Task: Find primary sources about Team Topologies" in result.output

    summary = store.summarize("research-worker")
    assert summary.completed_tasks == 1
    assert summary.success_rate == 1.0
    assert summary.avg_verifier_score == 0.8


def test_run_task_rejects_unknown_agent(tmp_path: Path):
    registry = AgentRegistry.from_directory(Path("examples/agents"))
    store = ExperienceStore(tmp_path / "experience.db")
    runner = AgentRunner(registry=registry, experience_store=store)

    try:
        runner.run_task(agent_id="missing-agent", task="Do work", task_id="x")
    except KeyError as exc:
        assert "Unknown agent" in str(exc)
    else:
        raise AssertionError("missing agent should fail")


def test_run_task_uses_injected_model_adapter_and_records_adapter_metadata(tmp_path: Path):
    registry = AgentRegistry.from_directory(Path("examples/agents"))
    store = ExperienceStore(tmp_path / "experience.db")
    adapter = FakeModelAdapter(output="fake model answer", provider="fake", model="unit-test-model")
    runner = AgentRunner(registry=registry, experience_store=store, model_adapter=adapter)

    result = runner.run_task(
        agent_id="research-worker",
        task="Find primary sources about agent harnesses",
        task_id="adapter-rt1",
    )

    assert result.output == "fake model answer"
    assert result.model_provider == "fake"
    assert result.model_name == "unit-test-model"
    assert adapter.last_prompt is not None
    assert "Find primary sources about agent harnesses" in adapter.last_prompt

    summary = store.summarize("research-worker")
    assert summary.completed_tasks == 1


def test_command_model_adapter_sends_prompt_to_command_stdin_and_returns_stdout():
    adapter = CommandModelAdapter(
        command=["python3.11", "-c", "import sys; print('MODEL:' + sys.stdin.read().splitlines()[-1])"],
        timeout_seconds=5,
    )

    response = adapter.generate("line one\nTask: Summarize source")

    assert response.text == "MODEL:Task: Summarize source"
    assert response.provider == "command"
    assert response.model == "python3.11 -c import sys; print('MODEL:' + sys.stdin.read().splitlines()[-1])"


def test_local_model_adapter_keeps_offline_deterministic_fallback():
    response = LocalModelAdapter().generate("Role prompt\nTask: Offline smoke")

    assert response.provider == "local"
    assert response.model == "deterministic"
    assert "Mode: local-deterministic-runner" in response.text
    assert "Task: Offline smoke" in response.text
