"""Agent registry — capability discovery and routing."""

from __future__ import annotations

from .types import AgentCard, A2AMessage


class AgentRegistry:
    """Register agents, discover capabilities, and route messages."""

    def __init__(self):
        self._agents: dict[str, AgentCard] = {}

    def register(self, card: AgentCard) -> AgentCard:
        self._agents[card.agent_id] = card
        return card

    def unregister(self, agent_id: str) -> bool:
        return self._agents.pop(agent_id, None) is not None

    def get(self, agent_id: str) -> AgentCard | None:
        return self._agents.get(agent_id)

    def list(self) -> list[AgentCard]:
        return list(self._agents.values())

    def resolve(self, message: A2AMessage) -> str:
        """Resolve the receiving agent for a message.

        Priority: explicit receiver → best capability match → error.
        """
        if message.receiver and message.receiver != "any":
            if message.receiver in self._agents:
                return message.receiver
            return ""
        return self.best_match(message.payload.get("task", ""))

    def best_match(self, task_text: str) -> str:
        """Agent with the highest skill overlap for a task description."""
        best_id = ""
        best_score = 0
        for agent_id, card in self._agents.items():
            score = card.matches(task_text)
            if score > best_score:
                best_score = score
                best_id = agent_id
        return best_id if best_score > 0 else ""

    def __len__(self) -> int:
        return len(self._agents)
