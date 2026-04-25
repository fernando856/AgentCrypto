from agentcrypto.hooks import HookRegistry


def test_register_and_fire():
    registry = HookRegistry()
    results = []
    registry.register("test_event", lambda **kw: results.append(kw))

    registry.fire("test_event", key="value")

    assert len(results) == 1
    assert results[0] == {"key": "value"}


def test_fire_returns_results():
    registry = HookRegistry()
    registry.register("sum", lambda a=0, b=0: a + b)

    results = registry.fire("sum", a=3, b=4)

    assert results == [7]


def test_fire_unknown_event():
    registry = HookRegistry()
    results = registry.fire("nonexistent")
    assert results == []


def test_multiple_callbacks():
    registry = HookRegistry()
    registry.register("evt", lambda: 1)
    registry.register("evt", lambda: 2)

    results = registry.fire("evt")

    assert results == [1, 2]


def test_list_events():
    registry = HookRegistry()
    registry.register("alpha", lambda: None)
    registry.register("beta", lambda: None)

    events = registry.list_events()

    assert "alpha" in events
    assert "beta" in events
