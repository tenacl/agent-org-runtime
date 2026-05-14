from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import json

from .models import EvalCase, LessonPackage


class LessonStore:
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    def save(self, package: LessonPackage) -> LessonPackage:
        path = self.root / f"{package.id}.json"
        path.write_text(json.dumps(asdict(package), ensure_ascii=False, indent=2), encoding="utf-8")
        return package

    def load(self, lesson_id: str) -> LessonPackage:
        data = json.loads((self.root / f"{lesson_id}.json").read_text(encoding="utf-8"))
        data["eval_case"] = EvalCase(**data["eval_case"])
        return LessonPackage(**data)
