"""Tests for AgentRegistry routing."""

from a2a_protocol_lite import AgentRegistry, AgentCard, A2AMessage


def _registry() -> AgentRegistry:
    r = AgentRegistry()
    r.register(AgentCard(agent_id="coder", name="Coder", skills=["python", "code", "debug"]))
    r.register(AgentCard(agent_id="researcher", name="Researcher", skills=["search", "research", "analyze"]))
    return r


class TestRegistry:
    def test_register_and_get(self):
        r = _registry()
        assert r.get("coder").name == "Coder"
        assert len(r) == 2

    def test_unregister(self):
        r = _registry()
        assert r.unregister("coder") is True
        assert r.get("coder") is None
        assert r.unregister("nope") is False

    def test_list(self):
        r = _registry()
        assert len(r.list()) == 2

    def test_best_match(self):
        r = _registry()
        assert r.best_match("write python code") == "coder"
        assert r.best_match("search for papers") == "researcher"

    def test_best_match_empty(self):
        r = _registry()
        assert r.best_match("something unrelated") == ""

    def test_resolve_explicit_receiver(self):
        r = _registry()
        msg = A2AMessage(type="task", sender="c", receiver="coder", payload={"task": "x"})
        assert r.resolve(msg) == "coder"

    def test_resolve_capability(self):
        r = _registry()
        msg = A2AMessage(type="task", sender="c", receiver="any", payload={"task": "debug the code"})
        assert r.resolve(msg) == "coder"

    def test_resolve_unknown_receiver(self):
        r = _registry()
        msg = A2AMessage(type="task", sender="c", receiver="ghost", payload={"task": "x"})
        assert r.resolve(msg) == ""

    def test_register_returns_card(self):
        r = AgentRegistry()
        card = r.register(AgentCard(agent_id="a", name="A"))
        assert card.agent_id == "a"
