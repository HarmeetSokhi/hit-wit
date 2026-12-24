"""Shared test helpers."""


class FakeClock:
    """A clock that tests move by hand, so nothing waits in real time."""

    def __init__(self, now: float = 1_000.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds
