from abc import ABC, abstractmethod


class PluginBase(ABC):

    name: str = "unnamed"
    version: str = "0.1.0"
    description: str = ""

    @abstractmethod
    def initialize(self, context: dict) -> None: ...

    @abstractmethod
    def execute(self, data: dict) -> dict: ...

    def shutdown(self) -> None:
        pass
