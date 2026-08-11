"""In-memory transport — simulates an A2A message bus between agents."""

from __future__ import annotations

import threading
from collections import deque
from typing import Callable

from .types import A2AMessage, Delivery
from .registry import AgentRegistry


class InMemoryTransport:
    """Thread-safe in-memory message bus.

    Agents subscribe handlers; send() routes via the registry
    (explicit receiver or capability match) and invokes the handler.
    """

    def __init__(self, registry: AgentRegistry | None = None):
        # NOTE: use explicit None check — AgentRegistry defines __len__, so
        # an empty registry is falsy and `registry or AgentRegistry()`
        # would silently create a second, disconnected instance.
        self.registry = registry if registry is not None else AgentRegistry()
        self._handlers: dict[str, Callable[[A2AMessage], None]] = {}
        self._lock = threading.Lock()
        self._log: deque[A2AMessage] = deque(maxlen=1000)

    def subscribe(self, agent_id: str, handler: Callable[[A2AMessage], None]) -> None:
        with self._lock:
            self._handlers[agent_id] = handler

    def unsubscribe(self, agent_id: str) -> None:
        with self._lock:
            self._handlers.pop(agent_id, None)

    def send(self, message: A2AMessage) -> Delivery:
        recipient = self.registry.resolve(message)
        if not recipient:
            return Delivery(delivered=False, error=f"no agent can handle task: {message.payload.get('task', '')[:50]}")
        with self._lock:
            handler = self._handlers.get(recipient)
            self._log.append(message)
        if handler is None:
            return Delivery(delivered=False, recipient=recipient,
                            error=f"agent '{recipient}' has no handler subscribed")
        handler(message)
        return Delivery(delivered=True, recipient=recipient)

    def log(self) -> list[A2AMessage]:
        return list(self._log)

    def clear_log(self) -> None:
        with self._lock:
            self._log.clear()
