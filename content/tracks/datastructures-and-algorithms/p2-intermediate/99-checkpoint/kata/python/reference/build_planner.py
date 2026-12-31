import heapq
from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class _Task:
    duration: int
    depends_on: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class _Analysis:
    """Everything derived from the tasks, computed once until the next add_task."""

    dependents: dict[str, list[str]]
    order: list[str]
    finish: dict[str, int]


class BuildPlanner:
    """Orders build tasks, finds cycles, and computes finish times and the critical path."""

    def __init__(self) -> None:
        self._tasks: dict[str, _Task] = {}
        self._cached: _Analysis | None = None

    def add_task(self, name: str, duration: int, depends_on: Iterable[str] = ()) -> None:
        """Adds a task; its dependencies may be added later."""
        unique = tuple(dict.fromkeys(depends_on))
        if not name.strip():
            raise ValueError("a task needs a name")
        if name in self._tasks:
            raise ValueError(f"duplicate task {name}")
        if duration < 0:
            raise ValueError(f"negative duration for {name}")
        if name in unique:
            raise ValueError(f"{name} depends on itself")
        self._tasks[name] = _Task(duration, unique)
        self._cached = None

    def order(self) -> list[str]:
        """Every task after its dependencies, the alphabetically smallest ready one first."""
        return self._acyclic().order.copy()

    def find_cycle(self) -> list[str] | None:
        """One cycle, which starts and ends with the same task."""
        self._analysis()  # checks that every dependency is known
        done: set[str] = set()
        for start in self._tasks:
            path = {start: 0}  # the tasks of the current path and their positions
            pending = [iter(self._tasks[start].depends_on)]  # what is left to try for each
            while start not in done:
                task = next(pending[-1], None)
                if task is None:
                    pending.pop()
                    done.add(path.popitem()[0])
                elif task in path:
                    return [*list(path)[path[task] :], task]
                elif task not in done:
                    path[task] = len(path)
                    pending.append(iter(self._tasks[task].depends_on))
        return None

    def earliest_finish(self, task: str) -> int:
        """When the task ends if everything independent runs in parallel."""
        self._require(task)
        return self._acyclic().finish[task]

    def total_time(self) -> int:
        """The latest finish of any task."""
        return max(self._acyclic().finish.values(), default=0)

    def critical_path(self) -> list[str]:
        """The chain of tasks that sets the total time, first task first."""
        finish = self._acyclic().finish
        path: list[str] = []
        candidates: Iterable[str] = self._tasks
        while candidates:
            # the latest finish, and the smallest name among equals
            path.append(min(candidates, key=lambda name: (-finish[name], name)))
            candidates = self._tasks[path[-1]].depends_on
        return path[::-1]

    def affected_by(self, task: str) -> list[str]:
        """Every task that depends on this one, directly or not, sorted by name."""
        self._require(task)
        dependents = self._analysis().dependents
        seen, queue = {task}, deque([task])
        while queue:
            for name in dependents[queue.popleft()]:
                if name not in seen:
                    seen.add(name)
                    queue.append(name)
        return sorted(seen - {task})

    def _require(self, task: str) -> None:
        if task not in self._tasks:
            raise ValueError(f"unknown task {task}")

    def _acyclic(self) -> _Analysis:
        analysis = self._analysis()
        if len(analysis.order) < len(self._tasks):
            raise RuntimeError("the tasks have a cycle")
        return analysis

    def _analysis(self) -> _Analysis:
        if self._cached is None:
            self._cached = self._analyse()
        return self._cached

    def _analyse(self) -> _Analysis:
        dependents: dict[str, list[str]] = {name: [] for name in self._tasks}
        for name, task in self._tasks.items():
            for dependency in task.depends_on:
                if dependency not in dependents:
                    raise RuntimeError(f"{name} depends on the unknown task {dependency}")
                dependents[dependency].append(name)
        waiting = {name: len(task.depends_on) for name, task in self._tasks.items()}
        ready = [name for name, count in waiting.items() if count == 0]
        heapq.heapify(ready)
        order: list[str] = []
        finish: dict[str, int] = {}
        while ready:
            name = heapq.heappop(ready)
            task = self._tasks[name]
            start = max((finish[dependency] for dependency in task.depends_on), default=0)
            finish[name] = start + task.duration
            order.append(name)
            for dependent in dependents[name]:
                waiting[dependent] -= 1
                if waiting[dependent] == 0:
                    heapq.heappush(ready, dependent)
        return _Analysis(dependents, order, finish)
