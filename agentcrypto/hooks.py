from collections import defaultdict
from typing import Any, Callable


class HookRegistry:

    def __init__(self):
        self._hooks: dict[str, list[Callable]] = defaultdict(list)

    def register(self, event_name: str, callback: Callable) -> None:
        self._hooks[event_name].append(callback)

    def fire(self, event_name: str, **kwargs: Any) -> list:
        results = []
        for callback in self._hooks.get(event_name, []):
            results.append(callback(**kwargs))
        return results

    def list_events(self) -> list[str]:
        return list(self._hooks.keys())
