import logging

from agentcrypto.plugin_manager import PluginManager

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main():
    manager = PluginManager(plugin_dir="plugins")
    manager.load_all()

    results = manager.execute_all({
        "action": "check",
        "symbol": "BTC",
        "currency": "USD",
    })

    for r in results:
        print(f"[{r['plugin']}] {r.get('result', r.get('error'))}")

    manager.shutdown_all()


if __name__ == "__main__":
    main()
