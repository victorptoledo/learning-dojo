/** Orders build tasks, finds cycles, and computes finish times and the critical path. */
export class BuildPlanner {
  /** Adds a task; its dependencies may be added later. */
  addTask(name: string, duration: number, dependsOn: Iterable<string> = []): void {
    throw new Error("todo add task");
  }

  /** Every task after its dependencies, the alphabetically smallest ready one first. */
  order(): string[] {
    throw new Error("todo order");
  }

  /** One cycle, which starts and ends with the same task. */
  findCycle(): string[] | undefined {
    throw new Error("todo find cycle");
  }

  /** When the task ends if everything independent runs in parallel. */
  earliestFinish(task: string): number {
    throw new Error("todo earliest finish");
  }

  /** The latest finish of any task. */
  totalTime(): number {
    throw new Error("todo total time");
  }

  /** The chain of tasks that sets the total time, first task first. */
  criticalPath(): string[] {
    throw new Error("todo critical path");
  }

  /** Every task that depends on this one, directly or not, sorted by name. */
  affectedBy(task: string): string[] {
    throw new Error("todo affected by");
  }
}
