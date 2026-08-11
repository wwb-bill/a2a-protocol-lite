"""Tests for InMemoryTransport, A2AClient, and A2AAgent."""

from a2a_protocol_lite import (
    AgentRegistry, AgentCard, InMemoryTransport,
    A2AClient, A2AAgent, A2AMessage,
)


def _setup() -> tuple[InMemoryTransport, A2AAgent, A2AClient]:
    registry = AgentRegistry()
    transport = InMemoryTransport(registry)
    agent = A2AAgent(transport, AgentCard(agent_id="coder", name="Coder", skills=["python", "code"]))
    agent.start()
    client = A2AClient(transport, agent_id="orchestrator")
    return transport, agent, client


class TestTransport:
    def test_send_routed_to_capability(self):
        transport, agent, client = _setup()
        msg = client.task("write python code")
        assert agent.message_count == 1
        assert agent.received[0].sender == "orchestrator"
        assert agent.received[0].payload["task"] == "write python code"

    def test_send_unroutable_fails(self):
        transport, agent, client = _setup()
        d = transport.send(A2AMessage(type="task", sender="c", receiver="any",
                                      payload={"task": "irrelevant gibberish"}))
        assert d.delivered is False
        assert "no agent can handle" in d.error

    def test_send_explicit_receiver(self):
        transport, agent, client = _setup()
        d = transport.send(A2AMessage(type="task", sender="c", receiver="coder",
                                      payload={"task": "anything"}))
        assert d.delivered is True
        assert d.recipient == "coder"

    def test_no_handler_delivery_error(self):
        registry = AgentRegistry()
        transport = InMemoryTransport(registry)
        # register card but never subscribe a handler
        registry.register(AgentCard(agent_id="lonely", name="L", skills=["x"]))
        d = transport.send(A2AMessage(type="task", sender="c", receiver="lonely", payload={"task": "x task"}))
        assert d.delivered is False
        assert "no handler" in d.error

    def test_log_records_messages(self):
        transport, agent, client = _setup()
        client.task("write python")
        client.task("debug code")
        assert len(transport.log()) == 2

    def test_result_correlation(self):
        transport, agent, client = _setup()
        task = client.task("write python", receiver="coder")
        result = client.result(task.msg_id, outcome="done", receiver="coder")
        assert result.type == "result"
        assert result.correlation_id == task.msg_id


class TestAgent:
    def test_start_stop(self):
        registry = AgentRegistry()
        transport = InMemoryTransport(registry)
        agent = A2AAgent(transport, AgentCard(agent_id="a", name="A", skills=["x"]))
        agent.start()
        assert registry.get("a") is not None
        agent.stop()
        assert registry.get("a") is None

    def test_stop_prevents_delivery(self):
        transport, agent, client = _setup()
        agent.stop()
        d = transport.send(A2AMessage(type="task", sender="c", receiver="coder", payload={"task": "x"}))
        assert d.delivered is False

    def test_message_count(self):
        transport, agent, client = _setup()
        assert agent.message_count == 0
        client.task("write python")
        client.task("debug code")
        assert agent.message_count == 2
