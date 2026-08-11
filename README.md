# 🤝 a2a-protocol-lite

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/wwb-bill/a2a-protocol-lite/actions/workflows/ci.yml/badge.svg)](https://github.com/wwb-bill/a2a-protocol-lite/actions/workflows/ci.yml)
[![No Dependencies](https://img.shields.io/badge/dependencies-zero-brightgreen)](#)

**Lightweight A2A (Agent-to-Agent) protocol.** A2A is the emerging cross-vendor agent interoperability standard — but in 2026 only Google ADK (native) and CrewAI support it. This library implements a minimal, zero-dependency subset: message envelopes, capability discovery, routing, and an in-memory transport — enough to build interoperable agent meshes without a heavyweight framework.

Complements [agent2agent](https://github.com/wwb-bill/agent2agent) (task envelopes) — a2a-protocol-lite adds the discovery + routing layer.

> Zero dependencies. Pure Python stdlib.

## Quick Start

```bash
pip install a2a-protocol-lite
```

## Usage

```python
from a2a_protocol_lite import AgentRegistry, AgentCard, InMemoryTransport, A2AClient, A2AAgent

registry = AgentRegistry()
transport = InMemoryTransport(registry)

# Start an agent: register card + subscribe handler
agent = A2AAgent(transport, AgentCard(agent_id="coder", name="Coder",
                                      skills=["python", "code", "debug"]))
agent.start()

# Send a task — routed to the best capability match
client = A2AClient(transport, agent_id="orchestrator")
client.task("write a python function")   # -> coder

print(agent.received[0].payload["task"])  # "write a python function"
```

## CLI

```bash
a2a-protocol-lite agents    # list registered agents
a2a-protocol-lite demo      # run an in-memory demo
```

## Message types

| Type | Purpose |
|------|---------|
| `task` | A task to execute (payload: `task`, plus extras) |
| `result` | Outcome for a task (`correlation_id` ties it back) |
| `event` | Async event stream |
| `error` | Failure notification |

## Routing

Explicit receiver wins; otherwise the registry picks the agent with the highest skill-overlap against the task text (`AgentCard.matches`).

## License

MIT © [wwb-bill](https://github.com/wwb-bill)
