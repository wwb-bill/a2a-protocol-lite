"""Client helpers — build and send A2A messages ergonomically."""

from __future__ import annotations

from typing import Any

from .types import A2AMessage, AgentCard
from .transport import InMemoryTransport


class A2AClient:
    """High-level client: create tasks, send, and correlate results."""

    def __init__(self, transport: InMemoryTransport, agent_id: str = "client"):
        self.transport = transport
        self.agent_id = agent_id

    def task(self, task_text: str, receiver: str = "any",
             payload: dict[str, Any] | None = None) -> A2AMessage:
        """Create and send a task message. Returns the sent message."""
        msg = A2AMessage(
            type="task",
            sender=self.agent_id,
            receiver=receiver,
            payload={"task": task_text, **(payload or {})},
        )
        self.transport.send(msg)
        return msg

    def result(self, correlation_id: str, outcome: Any,
               receiver: str, **extra) -> A2AMessage:
        """Send a result back for a previously received task."""
        msg = A2AMessage(
            type="result",
            sender=self.agent_id,
            receiver=receiver,
            payload={"outcome": outcome, **extra},
            correlation_id=correlation_id,
        )
        self.transport.send(msg)
        return msg


class A2AAgent:
    """Server-side wrapper: register a card and subscribe a handler."""

    def __init__(self, transport: InMemoryTransport, card: AgentCard):
        self.transport = transport
        self.card = card
        self.received: list[A2AMessage] = []

    def start(self) -> None:
        self.transport.registry.register(self.card)
        self.transport.subscribe(self.card.agent_id, self._on_message)

    def stop(self) -> None:
        self.transport.unsubscribe(self.card.agent_id)
        self.transport.registry.unregister(self.card.agent_id)

    def _on_message(self, msg: A2AMessage) -> None:
        self.received.append(msg)

    @property
    def message_count(self) -> int:
        return len(self.received)
