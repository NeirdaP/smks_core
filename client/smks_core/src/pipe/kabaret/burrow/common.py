from typing import Protocol


class BurrowTask(Protocol):
    """Mock Burrow (Kabaret) task class."""
    @staticmethod
    def name():
        return 'FakeBurrowTaskName'
