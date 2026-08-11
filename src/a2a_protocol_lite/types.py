"""Core types for a2a-protocol-lite."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class A2AMessage:
    """A wire-format message between agents (A2A-style envelope)."""

    type: str  # task, result, event, error
    sender: str
    receiver: str
    payload: dict[str, Any] = field(default_factory=dict)
    msg_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    ts: float = field(default_factory=time.time)
    correlation_id: str = ""  # ties a result back to its task

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> A2AMessage:
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in d.items() if k in known})


@dataclass
class AgentCard:
    """Agent discovery card — who the agent is and what it can do."""

    agent_id: str
    name: str
    skills: list[str] = field(default_factory=list)  # capability keywords
    endpoint: str = "memory://default"  # transport address
    description: str = ""
    version: str = "0.1.0"

    def matches(self, task_text: str) -> int:
        """Capability match score for a task description."""
        text = task_text.lower()
        return sum(1 for s in self.skills if s.lower() in text)


@dataclass
class Delivery:
    """Outcome of sending a message."""

    delivered: bool
    recipient: str = ""
    error: str = ""

    @property
    def ok(self) -> bool:
        return self.delivered
