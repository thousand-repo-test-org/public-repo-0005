"""Worker pool draining a JobQueue."""

import logging
import threading

from .queue import JobQueue

logger = logging.getLogger(__name__)


class WorkerPool:
    def __init__(self, queue: JobQueue, num_workers: int = 4):
        self.queue = queue
        self.num_workers = num_workers
        self._threads: list[threading.Thread] = []
        self.completed = 0
        self.failed = 0

    def start(self) -> None:
        for i in range(self.num_workers):
            t = threading.Thread(target=self._run, name=f"worker-{i}", daemon=True)
            t.start()
            self._threads.append(t)

    def _run(self) -> None:
        while True:
            job = self.queue.take()
            if job is None:
                return
            try:
                job.fn(*job.args, **job.kwargs)
                self.completed += 1
            except Exception:
                logger.exception("job failed (priority=%d)", job.priority)
                if job.retries_left > 0:
                    self.queue.submit(job.fn, *job.args, priority=job.priority + 1,
                                      retries=job.retries_left - 1, **job.kwargs)
                else:
                    self.failed += 1

    def join(self) -> None:
        self.queue.close()
        for t in self._threads:
            t.join()
