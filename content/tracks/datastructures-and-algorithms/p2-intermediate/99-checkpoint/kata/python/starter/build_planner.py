from collections.abc import Iterable


class BuildPlanner:
    """Orders build tasks, finds cycles, and computes finish times and the critical path."""

    def __init__(self) -> None:
        raise NotImplementedError("todo build planner")

    def add_task(self, name: str, duration: int, depends_on: Iterable[str] = ()) -> None:
        """Adds a task; its dependencies may be added later."""
        raise NotImplementedError("todo add task")

    def order(self) -> list[str]:
        """Every task after its dependencies, the alphabetically smallest ready one first."""
        raise NotImplementedError("todo order")

    def find_cycle(self) -> list[str] | None:
        """One cycle, which starts and ends with the same task."""
        raise NotImplementedError("todo find cycle")

    def earliest_finish(self, task: str) -> int:
        """When the task ends if everything independent runs in parallel."""
        raise NotImplementedError("todo earliest finish")

    def total_time(self) -> int:
        """The latest finish of any task."""
        raise NotImplementedError("todo total time")

    def critical_path(self) -> list[str]:
        """The chain of tasks that sets the total time, first task first."""
        raise NotImplementedError("todo critical path")

    def affected_by(self, task: str) -> list[str]:
        """Every task that depends on this one, directly or not, sorted by name."""
        raise NotImplementedError("todo affected by")
