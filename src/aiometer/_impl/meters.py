import anyio

from .utils import check_strictly_positive


class MeterState:
    async def wait_task_can_start(self) -> None:
        raise NotImplementedError  # pragma: no cover

    async def notify_task_started(self) -> None:
        raise NotImplementedError  # pragma: no cover

    async def notify_task_finished(self) -> None:
        raise NotImplementedError  # pragma: no cover


class Meter:
    async def new_state(self) -> MeterState:
        raise NotImplementedError  # pragma: no cover


class HardLimitMeter(Meter):
    class State(MeterState):
        def __init__(self, max_at_once: int) -> None:
            self.semaphore = anyio.Semaphore(max_at_once)

        async def wait_task_can_start(self) -> None:
            # anyio semaphore interface has no '.acquire()'.
            await self.semaphore.__aenter__()

        async def notify_task_started(self) -> None:
            pass

        async def notify_task_finished(self) -> None:
            # anyio semaphore interface has no '.release()'.
            await self.semaphore.__aexit__(None, None, None)

    def __init__(self, max_at_once: int) -> None:
        check_strictly_positive("max_at_once", max_at_once)
        self.max_at_once = max_at_once

    async def new_state(self) -> MeterState:
        return type(self).State(self.max_at_once)


class RateLimitMeter(Meter):
    class State(MeterState):

        def __init__(self, max_per_second: float) -> None:
            """TODO: Implement this function"""
            self.max_per_second = max_per_second
            self.period = 1.0
            self.next_start_time = 0.0

        @property
        def task_delta(self) -> float:
            """TODO: Implement this function"""
            return 1.0 / self.max_per_second

    def __init__(self, max_per_second: float) -> None:
        check_strictly_positive("max_per_second", max_per_second)
        self.max_per_second = max_per_second

    async def new_state(self) -> MeterState:
        return type(self).State(self.max_per_second)
