# 🤝 a2a-protocol-lite

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

**轻量级 A2A(Agent-to-Agent)协议。** A2A 是新兴的跨供应商 agent 互操作标准——但 2026 年只有 Google ADK(原生)和 CrewAI 支持。本库实现最小、零依赖的子集:消息信封、能力发现、路由、内存传输——无需重型框架即可构建互操作的 agent 网络。

配套 [agent2agent](https://github.com/wwb-bill/agent2agent)(任务信封)— a2a-protocol-lite 增加发现与路由层。零依赖。

```python
from a2a_protocol_lite import AgentRegistry, AgentCard, InMemoryTransport, A2AClient, A2AAgent

transport = InMemoryTransport(AgentRegistry())
agent = A2AAgent(transport, AgentCard(agent_id="coder", name="Coder", skills=["python", "code"]))
agent.start()
A2AClient(transport).task("write a python function")  # 按能力路由到 coder
```

```bash
pip install a2a-protocol-lite
a2a-protocol-lite agents
a2a-protocol-lite demo
```

MIT © [wwb-bill](https://github.com/wwb-bill)
