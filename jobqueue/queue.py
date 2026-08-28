"""In-process job queue with priorities and a worker pool."""

import heapq
import itertools
import threading
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(order=True)
class Job:
    priority: int
    sequence: int
    fn: Callable[..., Any] = field(compare=False)
    args: tuple = field(compare=False, default=())
    kwargs: dict = field(compare=False, default_factory=dict)
    retries_left: int = field(compare=False, default=0)


class JobQueue:
    def __init__(self):
        self._heap: list[Job] = []
        self._counter = itertools.count()
        self._lock = threading.Lock()
        self._not_empty = threading.Condition(self._lock)
        self._closed = False

    def submit(self, fn: Callable[..., Any], *args, priority: int = 10, retries: int = 0, **kwargs) -> None:
        job = Job(priority, next(self._counter), fn, args, kwargs, retries)
        with self._not_empty:
            if self._closed:
                raise RuntimeError("queue is closed")
            heapq.heappush(self._heap, job)
            self._not_empty.notify()

    def take(self, timeout: float | None = None) -> Job | None:
        with self._not_empty:
            while not self._heap and not self._closed:
                if not self._not_empty.wait(timeout):
                    return None
            if not self._heap:
                return None
            return heapq.heappop(self._heap)

    def close(self) -> None:
        with self._not_empty:
            self._closed = True
            self._not_empty.notify_all()
