import logging

from agentcrypto.plugin_base import PluginBase

logger = logging.getLogger("agentcrypto.logger_plugin")


class LoggerPlugin(PluginBase):

    name = "logger"
    version = "0.1.0"
    description = "Logs all plugin activity"

    def initialize(self, context: dict) -> None:
        hooks = context["hooks"]
        hooks.register("on_execute_before", self._log_before)
        hooks.register("on_execute_after", self._log_after)

    def execute(self, data: dict) -> dict:
        logger.info("Logger observed execution with data: %s", data)
        return {"logged": True}

    def _log_before(self, **kwargs):
        logger.info("Execution starting: %s", kwargs)

    def _log_after(self, **kwargs):
        logger.info("Execution complete: %s", kwargs)
