import { MinHeap } from "./minHeap.ts";

interface Task {
  readonly duration: number;
  readonly dependsOn: ReadonlySet<string>;
}

/** Everything derived from the tasks, computed once until the next addTask. */
interface Analysis {
  readonly dependents: ReadonlyMap<string, readonly string[]>;
  readonly order: readonly string[];
  readonly finish: ReadonlyMap<string, number>;
}

/** Orders build tasks, finds cycles, and computes finish times and the critical path. */
export class BuildPlanner {
  private readonly tasks = new Map<string, Task>();
  private cached: Analysis | undefined;

  /** Adds a task; its dependencies may be added later. */
  addTask(name: string, duration: number, dependsOn: Iterable<string> = []): void {
    const unique = new Set(dependsOn);
    if (name.trim() === "") {
      throw new RangeError("a task needs a name");
    }
    if (this.tasks.has(name)) {
      throw new RangeError(`duplicate task ${name}`);
    }
    if (duration < 0) {
      throw new RangeError(`negative duration for ${name}`);
    }
    if (unique.has(name)) {
      throw new RangeError(`${name} depends on itself`);
    }
    this.tasks.set(name, { duration, dependsOn: unique });
    this.cached = undefined;
  }

  /** Every task after its dependencies, the alphabetically smallest ready one first. */
  order(): string[] {
    return [...this.acyclic().order];
  }

  /** One cycle, which starts and ends with the same task. */
  findCycle(): string[] | undefined {
    this.analysis(); // checks that every dependency is known
    const done = new Set<string>();
    for (const start of this.tasks.keys()) {
      if (done.has(start)) {
        continue;
      }
      const path = [start];
      const position = new Map([[start, 0]]);
      const pending = [this.task(start).dependsOn.values()]; // what is left to try for each
      while (path.length > 0) {
        const next = pending.at(-1)!.next();
        if (next.done) {
          pending.pop();
          const finished = path.pop()!;
          position.delete(finished);
          done.add(finished);
          continue;
        }
        const at = position.get(next.value);
        if (at !== undefined) {
          return [...path.slice(at), next.value];
        }
        if (!done.has(next.value)) {
          position.set(next.value, path.length);
          path.push(next.value);
          pending.push(this.task(next.value).dependsOn.values());
        }
      }
    }
    return undefined;
  }

  /** When the task ends if everything independent runs in parallel. */
  earliestFinish(task: string): number {
    this.task(task);
    return this.acyclic().finish.get(task)!;
  }

  /** The latest finish of any task. */
  totalTime(): number {
    return this.acyclic().finish.values().reduce((latest, finish) => Math.max(latest, finish), 0);
  }

  /** The chain of tasks that sets the total time, first task first. */
  criticalPath(): string[] {
    const { finish } = this.acyclic();
    const path: string[] = [];
    let candidates: Iterable<string> = this.tasks.keys();
    while (true) {
      let best: string | undefined;
      for (const name of candidates) {
        const later = best === undefined ? 1 : finish.get(name)! - finish.get(best)!;
        if (later > 0 || (later === 0 && name < best!)) {
          best = name;
        }
      }
      if (best === undefined) {
        return path.reverse();
      }
      path.push(best);
      candidates = this.task(best).dependsOn;
    }
  }

  /** Every task that depends on this one, directly or not, sorted by name. */
  affectedBy(task: string): string[] {
    this.task(task);
    const { dependents } = this.analysis();
    const seen = new Set([task]);
    for (const name of seen) { // a Set also visits what is added during the loop
      dependents.get(name)!.forEach((dependent) => seen.add(dependent));
    }
    seen.delete(task);
    return [...seen].sort();
  }

  private task(name: string): Task {
    const task = this.tasks.get(name);
    if (!task) {
      throw new RangeError(`unknown task ${name}`);
    }
    return task;
  }

  private acyclic(): Analysis {
    const analysis = this.analysis();
    if (analysis.order.length < this.tasks.size) {
      throw new Error("the tasks have a cycle");
    }
    return analysis;
  }

  private analysis(): Analysis {
    this.cached ??= this.analyse();
    return this.cached;
  }

  private analyse(): Analysis {
    const dependents = new Map<string, string[]>();
    for (const name of this.tasks.keys()) {
      dependents.set(name, []);
    }
    const waiting = new Map<string, number>();
    const ready = new MinHeap<string>((a, b) => (a < b ? -1 : a > b ? 1 : 0));
    for (const [name, { dependsOn }] of this.tasks) {
      for (const dependency of dependsOn) {
        const others = dependents.get(dependency);
        if (!others) {
          throw new Error(`${name} depends on the unknown task ${dependency}`);
        }
        others.push(name);
      }
      waiting.set(name, dependsOn.size);
      if (dependsOn.size === 0) {
        ready.add(name);
      }
    }
    const order: string[] = [];
    const finish = new Map<string, number>();
    for (let name = ready.poll(); name !== undefined; name = ready.poll()) {
      const { duration, dependsOn } = this.task(name);
      let start = 0;
      for (const dependency of dependsOn) {
        start = Math.max(start, finish.get(dependency)!);
      }
      finish.set(name, start + duration);
      order.push(name);
      for (const dependent of dependents.get(name)!) {
        const left = waiting.get(dependent)! - 1;
        waiting.set(dependent, left);
        if (left === 0) {
          ready.add(dependent);
        }
      }
    }
    return { dependents, order, finish };
  }
}
