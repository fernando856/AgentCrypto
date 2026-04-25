import importlib.util
import inspect
import logging
from pathlib import Path

from agentcrypto.hooks import HookRegistry
from agentcrypto.plugin_base import PluginBase

logger = logging.getLogger(__name__)


class PluginManager:

    def __init__(self, plugin_dir: str = "plugins"):
        self.plugin_dir = Path(plugin_dir)
        self.plugins: list[PluginBase] = []
        self.hooks = HookRegistry()
        self.context: dict = {"hooks": self.hooks}

    def discover(self) -> list[type[PluginBase]]:
        found: list[type[PluginBase]] = []
        for filepath in sorted(self.plugin_dir.glob("*.py")):
            if filepath.name.startswith("_"):
                continue
            spec = importlib.util.spec_from_file_location(filepath.stem, filepath)
            if spec is None or spec.loader is None:
                continue
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            for _, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, PluginBase) and obj is not PluginBase:
                    found.append(obj)
        return found

    def load_all(self) -> None:
        classes = self.discover()
        for cls in classes:
            try:
                instance = cls()
                instance.initialize(self.context)
                self.plugins.append(instance)
                logger.info("Loaded plugin: %s v%s", instance.name, instance.version)
            except Exception:
                logger.exception("Failed to load %s", cls.__name__)

    def execute_all(self, data: dict) -> list[dict]:
        self.hooks.fire("on_execute_before", data=data)
        results = []
        for plugin in self.plugins:
            try:
                result = plugin.execute(data)
                results.append({"plugin": plugin.name, "result": result})
            except Exception as e:
                logger.error("Plugin %s failed: %s", plugin.name, e)
                results.append({"plugin": plugin.name, "error": str(e)})
        self.hooks.fire("on_execute_after", data=data, results=results)
        return results

    def shutdown_all(self) -> None:
        self.hooks.fire("on_shutdown")
        for plugin in self.plugins:
            try:
                plugin.shutdown()
            except Exception:
                logger.exception("Shutdown error in %s", plugin.name)
