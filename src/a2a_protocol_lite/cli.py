"""CLI for a2a-protocol-lite."""

from __future__ import annotations

import json
import sys

from .types import A2AMessage, AgentCard
from .registry import AgentRegistry
from .transport import InMemoryTransport
from .client import A2AClient, A2AAgent


def _utf8_stdout() -> None:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _demo_registry() -> tuple[AgentRegistry, InMemoryTransport]:
    registry = AgentRegistry()
    registry.register(AgentCard(agent_id="coder", name="Coder",
                                skills=["python", "code", "debug"], endpoint="memory://coder"))
    registry.register(AgentCard(agent_id="researcher", name="Researcher",
                                skills=["search", "research", "analyze"], endpoint="memory://researcher"))
    return registry, InMemoryTransport(registry)


def main(argv: list[str] | None = None) -> None:
    args = list(argv) if argv is not None else sys.argv[1:]
    if not args or args[0] in ("--help", "-h"):
        print("a2a-protocol-lite — lightweight A2A (agent-to-agent) protocol, zero-dep")
        print("\nUsage:")
        print("  a2a-protocol-lite demo                        Run an in-memory demo")
        print("  a2a-protocol-lite agents                      List registered agents")
        sys.exit(0)

    if args[0] == "agents":
        registry, _ = _demo_registry()
        for card in registry.list():
            print(f"  {card.agent_id:12s} {card.name:12s} skills={', '.join(card.skills)}")
        sys.exit(0)

    if args[0] == "demo":
        registry, transport = _demo_registry()
        agent = A2AAgent(transport, AgentCard(agent_id="coder", name="Coder",
                                              skills=["python", "code"], endpoint="memory://coder"))
        agent.start()
        client = A2AClient(transport, agent_id="orchestrator")
        msg = client.task("write a python function", receiver="any")
        print(f"task sent: {msg.msg_id} -> {msg.receiver}")
        print(f"coder received: {agent.message_count} message(s)")
        agent.stop()
        sys.exit(0)

    print(f"Unknown: {args[0]}", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    _utf8_stdout()
    main()
