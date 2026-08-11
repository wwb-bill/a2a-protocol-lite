"""a2a-protocol-lite — lightweight A2A (agent-to-agent) protocol.

A2A (Agent2Agent) is the emerging cross-vendor agent interoperability
protocol. This library implements a minimal, zero-dependency subset:
message envelopes, capability discovery, routing, and an in-memory
transport — enough to build interoperable agent meshes without adopting
a heavyweight framework.

Usage:
    from a2a_protocol_lite import AgentRegistry, AgentCard, InMemoryTransport, A2AClient, A2AAgent

    registry = AgentRegistry()
    transport = InMemoryTransport(registry)

    agent = A2AAgent(transport, AgentCard(agent_id="coder", name="Coder", skills=["python", "code"]))
    agent.start()

    client = A2AClient(transport)
    client.task("write a python function")   # routed to coder by capability
"""

from .types import A2AMessage, AgentCard, Delivery
from .registry import AgentRegistry
from .transport import InMemoryTransport
from .client import A2AClient, A2AAgent

__version__ = "0.1.0"

__all__ = [
    "A2AMessage",
    "AgentCard",
    "Delivery",
    "AgentRegistry",
    "InMemoryTransport",
    "A2AClient",
    "A2AAgent",
]
