from agentcrypto.plugin_base import PluginBase


class PriceCheckPlugin(PluginBase):

    name = "price_check"
    version = "0.1.0"
    description = "Check cryptocurrency prices"

    def initialize(self, context: dict) -> None:
        self.context = context
        context["hooks"].register("on_price_update", self._on_price_update)

    def execute(self, data: dict) -> dict:
        symbol = data.get("symbol", "BTC")
        return {"symbol": symbol, "price": 67000.00, "source": "mock"}

    def _on_price_update(self, **kwargs):
        print(f"[price_check] Price updated: {kwargs}")
