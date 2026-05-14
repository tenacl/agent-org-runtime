from __future__ import annotations

import hashlib

from .lesson import LessonStore
from .models import EvalCase, LessonPackage


class TrainingLoop:
    def __init__(self, lesson_store: LessonStore):
        self.lesson_store = lesson_store

    def create_lesson_from_failure(
        self,
        teacher_id: str,
        student_id: str,
        task: str,
        failure: str,
        correction: str,
        rubric: list[str],
    ) -> LessonPackage:
        lesson_id = self._stable_id(teacher_id, student_id, task, failure)
        package = LessonPackage(
            id=lesson_id,
            teacher_id=teacher_id,
            student_id=student_id,
            task=task,
            failure=failure,
            rule=correction,
            eval_case=EvalCase(task=task, expected_behaviors=rubric),
        )
        return self.lesson_store.save(package)

    @staticmethod
    def _stable_id(*parts: str) -> str:
        digest = hashlib.sha256("|".join(parts).encode("utf-8")).hexdigest()[:12]
        return f"lesson-{digest}"
