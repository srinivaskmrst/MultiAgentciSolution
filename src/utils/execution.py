"""Execution timing."""
import time
from dataclasses import dataclass, field
@dataclass
class ExecutionTimer:
    operation: str
    started_at: float = field(default_factory=time.perf_counter)
    elapsed_ms: float | None = None
    def stop(self) -> float:
        if self.elapsed_ms is None:
            self.elapsed_ms = round((time.perf_counter() - self.started_at) * 1000, 2)
        return self.elapsed_ms
