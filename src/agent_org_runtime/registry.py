from __future__ import annotations

from pathlib import Path
import yaml

from .models import AgentCard


class AgentRegistry:
    def __init__(self, cards: dict[str, AgentCard]):
        self._cards = cards

    @classmethod
    def from_directory(cls, directory: Path) -> "AgentRegistry":
        cards: dict[str, AgentCard] = {}
        for path in sorted(directory.glob("*.yaml")):
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
            card = AgentCard.from_dict(data)
            cards[card.id] = card
        if not cards:
            raise ValueError(f"No agent cards found in {directory}")
        return cls(cards)

    def get(self, agent_id: str) -> AgentCard:
        try:
            return self._cards[agent_id]
        except KeyError as exc:
            raise KeyError(f"Unknown agent: {agent_id}") from exc

    def list(self) -> list[AgentCard]:
        return list(self._cards.values())
