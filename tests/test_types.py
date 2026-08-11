"""Tests for A2AMessage and AgentCard."""

from a2a_protocol_lite import A2AMessage, AgentCard


class TestMessage:
    def test_create_task(self):
        m = A2AMessage(type="task", sender="a", receiver="b", payload={"task": "hello"})
        assert m.type == "task"
        assert m.sender == "a"
        assert m.receiver == "b"
        assert len(m.msg_id) == 12

    def test_serialization_roundtrip(self):
        m = A2AMessage(type="result", sender="b", receiver="a",
                       payload={"outcome": "done"}, correlation_id="c1")
        d = m.to_dict()
        restored = A2AMessage.from_dict(d)
        assert restored.type == "result"
        assert restored.payload["outcome"] == "done"
        assert restored.correlation_id == "c1"
        assert restored.msg_id == m.msg_id

    def test_from_dict_ignores_unknown_fields(self):
        d = {"type": "task", "sender": "x", "receiver": "y", "bogus": 42}
        m = A2AMessage.from_dict(d)
        assert m.sender == "x"
        assert not hasattr(m, "bogus")

    def test_unique_ids(self):
        m1 = A2AMessage(type="task", sender="a", receiver="b")
        m2 = A2AMessage(type="task", sender="a", receiver="b")
        assert m1.msg_id != m2.msg_id


class TestAgentCard:
    def test_matches_skill(self):
        card = AgentCard(agent_id="coder", name="C", skills=["python", "code"])
        assert card.matches("write python code") == 2

    def test_no_match(self):
        card = AgentCard(agent_id="coder", name="C", skills=["python"])
        assert card.matches("analyze sales data") == 0

    def test_case_insensitive(self):
        card = AgentCard(agent_id="r", name="R", skills=["Search"])
        assert card.matches("run a SEARCH query") == 1
