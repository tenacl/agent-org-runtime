from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .experience import ExperienceStore
from .lesson import LessonStore
from .model_adapter import build_model_adapter
from .promotion import PromotionPolicy
from .registry import AgentRegistry
from .runner import AgentRunner
from .training import TrainingLoop


def app() -> None:
    parser = argparse.ArgumentParser(prog="agent-org", description="Agent organization runtime MVP")
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list-agents", help="List registered agent cards")
    list_parser.add_argument("--agents-dir", default="examples/agents")

    record = sub.add_parser("record-result", help="Record verified task outcome")
    record.add_argument("--db", default=".agent-org/experience.db")
    record.add_argument("--agent-id", required=True)
    record.add_argument("--task-id", required=True)
    record.add_argument("--success", action="store_true")
    record.add_argument("--verifier-score", type=float, required=True)
    record.add_argument("--revision-loops", type=int, default=0)
    record.add_argument("--policy-violations", type=int, default=0)

    evaluate = sub.add_parser("evaluate-promotion", help="Evaluate promotion eligibility from evidence")
    evaluate.add_argument("--agents-dir", default="examples/agents")
    evaluate.add_argument("--db", default=".agent-org/experience.db")
    evaluate.add_argument("--agent-id", required=True)

    run_task = sub.add_parser("run-task", help="Run a task through an Agent Card and record first-pass evidence")
    run_task.add_argument("--agents-dir", default="examples/agents")
    run_task.add_argument("--db", default=".agent-org/experience.db")
    run_task.add_argument("--agent-id", required=True)
    run_task.add_argument("--task", required=True)
    run_task.add_argument("--task-id")
    run_task.add_argument(
        "--model-adapter",
        choices=["local", "command"],
        default="local",
        help="Model backend to use. local is deterministic/offline; command sends the prompt to --model-command stdin.",
    )
    run_task.add_argument("--model-command", help="Shell command used when --model-adapter=command")

    lesson = sub.add_parser("lesson-from-failure", help="Create a lesson package from a verified failure")
    lesson.add_argument("--lessons-dir", default=".agent-org/lessons")
    lesson.add_argument("--teacher-id", required=True)
    lesson.add_argument("--student-id", required=True)
    lesson.add_argument("--task", required=True)
    lesson.add_argument("--failure", required=True)
    lesson.add_argument("--correction", required=True)
    lesson.add_argument("--rubric", action="append", required=True)

    args = parser.parse_args()

    if args.command == "list-agents":
        registry = AgentRegistry.from_directory(Path(args.agents_dir))
        print(json.dumps([asdict(card) for card in registry.list()], default=str, ensure_ascii=False, indent=2))
        return

    if args.command == "record-result":
        store = ExperienceStore(Path(args.db))
        store.record_result(args.agent_id, args.task_id, args.success, args.verifier_score, args.revision_loops, args.policy_violations)
        print(json.dumps({"recorded": True, "agent_id": args.agent_id, "task_id": args.task_id}, ensure_ascii=False))
        return

    if args.command == "evaluate-promotion":
        registry = AgentRegistry.from_directory(Path(args.agents_dir))
        store = ExperienceStore(Path(args.db))
        decision = PromotionPolicy(registry, store).evaluate(args.agent_id)
        print(json.dumps(asdict(decision), default=str, ensure_ascii=False, indent=2))
        return

    if args.command == "run-task":
        registry = AgentRegistry.from_directory(Path(args.agents_dir))
        store = ExperienceStore(Path(args.db))
        model_adapter = build_model_adapter(args.model_adapter, args.model_command)
        result = AgentRunner(registry=registry, experience_store=store, model_adapter=model_adapter).run_task(
            agent_id=args.agent_id,
            task=args.task,
            task_id=args.task_id,
        )
        print(json.dumps(asdict(result), default=str, ensure_ascii=False, indent=2))
        return

    if args.command == "lesson-from-failure":
        package = TrainingLoop(LessonStore(Path(args.lessons_dir))).create_lesson_from_failure(
            teacher_id=args.teacher_id,
            student_id=args.student_id,
            task=args.task,
            failure=args.failure,
            correction=args.correction,
            rubric=args.rubric,
        )
        print(json.dumps(asdict(package), ensure_ascii=False, indent=2))
        return


if __name__ == "__main__":
    app()
