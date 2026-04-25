import textwrap
from pathlib import Path

from agentcrypto.plugin_manager import PluginManager


def _create_plugin(tmp_path: Path, name: str, code: str) -> None:
    (tmp_path / f"{name}.py").write_text(textwrap.dedent(code))


def test_discover_finds_plugins(tmp_path):
    _create_plugin(tmp_path, "my_plugin", """\
        from agentcrypto.plugin_base import PluginBase

        class MyPlugin(PluginBase):
            name = "my_plugin"

            def initialize(self, context):
                pass

            def execute(self, data):
                return {"ok": True}
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    classes = manager.discover()

    assert len(classes) == 1
    assert classes[0].name == "my_plugin"


def test_discover_ignores_underscore_files(tmp_path):
    _create_plugin(tmp_path, "_private", """\
        from agentcrypto.plugin_base import PluginBase

        class Private(PluginBase):
            def initialize(self, context): pass
            def execute(self, data): return {}
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    classes = manager.discover()

    assert len(classes) == 0


def test_load_and_execute(tmp_path):
    _create_plugin(tmp_path, "adder", """\
        from agentcrypto.plugin_base import PluginBase

        class AdderPlugin(PluginBase):
            name = "adder"

            def initialize(self, context):
                pass

            def execute(self, data):
                return {"sum": data.get("a", 0) + data.get("b", 0)}
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    manager.load_all()

    assert len(manager.plugins) == 1

    results = manager.execute_all({"a": 3, "b": 5})

    assert len(results) == 1
    assert results[0]["plugin"] == "adder"
    assert results[0]["result"] == {"sum": 8}


def test_execute_handles_plugin_error(tmp_path):
    _create_plugin(tmp_path, "broken", """\
        from agentcrypto.plugin_base import PluginBase

        class BrokenPlugin(PluginBase):
            name = "broken"

            def initialize(self, context):
                pass

            def execute(self, data):
                raise RuntimeError("boom")
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    manager.load_all()
    results = manager.execute_all({})

    assert len(results) == 1
    assert "error" in results[0]
    assert "boom" in results[0]["error"]


def test_shutdown_called(tmp_path):
    _create_plugin(tmp_path, "tracker", """\
        from agentcrypto.plugin_base import PluginBase

        class TrackerPlugin(PluginBase):
            name = "tracker"
            shut_down = False

            def initialize(self, context):
                pass

            def execute(self, data):
                return {}

            def shutdown(self):
                TrackerPlugin.shut_down = True
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    manager.load_all()
    manager.shutdown_all()

    assert manager.plugins[0].shut_down is True


def test_hooks_fired_during_execution(tmp_path):
    _create_plugin(tmp_path, "hooker", """\
        from agentcrypto.plugin_base import PluginBase

        class HookPlugin(PluginBase):
            name = "hook_test"
            before_called = False
            after_called = False

            def initialize(self, context):
                hooks = context["hooks"]
                hooks.register("on_execute_before", self._before)
                hooks.register("on_execute_after", self._after)

            def execute(self, data):
                return {"ok": True}

            def _before(self, **kwargs):
                HookPlugin.before_called = True

            def _after(self, **kwargs):
                HookPlugin.after_called = True
    """)

    manager = PluginManager(plugin_dir=str(tmp_path))
    manager.load_all()
    manager.execute_all({})

    assert manager.plugins[0].before_called is True
    assert manager.plugins[0].after_called is True
