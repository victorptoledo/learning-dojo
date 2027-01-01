/** An explicit-state model checker for small concurrent programs. */

/** A number, or the name of one of the thread's registers. */
export type Operand = number | string;

export type Comparison = "==" | "!=" | "<" | ">=";

/** One atomic step of a thread. */
export type Instr =
  | ["load", register: string, variable: string]
  | ["store", variable: string, operand: Operand]
  | ["set", register: string, operand: Operand]
  | ["add", register: string, operand: Operand]
  | ["cas", register: string, variable: string, expected: Operand, replacement: Operand]
  | ["lock", name: string]
  | ["unlock", name: string]
  | ["jump", target: number]
  | ["jump_if", register: string, comparison: Comparison, operand: Operand, target: number]
  | ["critical"];

export type Program = readonly (readonly Instr[])[];

export type Values = Readonly<Record<string, number>>;

/**
 * One global state: every thread's program counter and registers (a missing register is 0), the
 * shared variables, and which thread holds each lock that is taken.
 */
export interface State {
  readonly pcs: readonly number[];
  readonly registers: readonly Values[];
  readonly shared: Values;
  readonly holders: Values;
}

/** The same text for equal states, whatever the order in which their values were written. */
export function stateKey(state: State): string {
  const sorted = (values: Values) => Object.entries(values).sort(([a], [b]) => (a < b ? -1 : 1));
  return JSON.stringify([state.pcs, state.registers.map(sorted), sorted(state.shared), sorted(state.holders)]);
}

/** What an exploration found; the schedules are lists of thread numbers. */
export interface Report {
  states: number;
  finals: State[];
  violation: number[] | null;
  deadlock: number[] | null;
}

/** The values that a shared variable can have when every thread has finished. */
export function finalValues(report: Report, variable: string): Set<number> {
  return new Set(report.finals.map((state) => state.shared[variable]!));
}

/** A thread did something the machine forbids, such as releasing a lock it does not hold. */
export class ProgramError extends Error {
  override name = "ProgramError";
}

/** The exploration reached more states than it was allowed to visit. */
export class StateSpaceTooLarge extends Error {
  override name = "StateSpaceTooLarge";
}

/** Rejects unknown variables and bad jump targets. */
export function validate(threads: Program, shared: Values): void {
  for (const [t, code] of threads.entries()) {
    for (const [i, instr] of code.entries()) {
      const where = `thread ${t}, instruction ${i}`;
      const variable = variableOf(instr);
      if (variable !== undefined && !Object.hasOwn(shared, variable)) {
        throw new RangeError(`${where}: unknown variable ${variable}`);
      }
      const target = targetOf(instr) ?? 0;
      if (!Number.isInteger(target) || target < 0 || target > code.length) {
        throw new RangeError(`${where}: jump target ${target} is outside the thread`);
      }
    }
  }
}

export function initialState(threads: Program, shared: Values): State {
  return { pcs: threads.map(() => 0), registers: threads.map(() => ({})), shared, holders: {} };
}

/** The threads that can take a step: not finished, and not waiting for a lock. */
export function enabled(threads: Program, state: State): number[] {
  return [...threads.keys()].filter((t) => {
    const instr = threads[t]![state.pcs[t]!];
    return instr !== undefined && !(instr[0] === "lock" && Object.hasOwn(state.holders, instr[1]));
  });
}

/** The state after one atomic step of a thread. The given state is not changed. */
export function step(threads: Program, state: State, thread: number): State {
  const instr = threads[thread]![state.pcs[thread]!]!;
  const registers: Record<string, number> = { ...state.registers[thread] };
  const shared: Record<string, number> = { ...state.shared };
  const holders: Record<string, number> = { ...state.holders };
  const value = (operand: Operand) => (typeof operand === "number" ? operand : (registers[operand] ?? 0));
  let next = state.pcs[thread]! + 1;
  switch (instr[0]) {
    case "load": {
      const [, register, variable] = instr;
      registers[register] = shared[variable]!;
      break;
    }
    case "store": {
      const [, variable, operand] = instr;
      shared[variable] = value(operand);
      break;
    }
    case "set": {
      const [, register, operand] = instr;
      registers[register] = value(operand);
      break;
    }
    case "add": {
      const [, register, operand] = instr;
      registers[register] = value(register) + value(operand);
      break;
    }
    case "cas": {
      const [, register, variable, expected, replacement] = instr;
      const swap = shared[variable] === value(expected);
      if (swap) shared[variable] = value(replacement);
      registers[register] = swap ? 1 : 0;
      break;
    }
    case "lock":
      holders[instr[1]] = thread;
      break;
    case "unlock":
      if (holders[instr[1]] !== thread) {
        throw new ProgramError(`thread ${thread} unlocks ${instr[1]}, which it does not hold`);
      }
      delete holders[instr[1]];
      break;
    case "jump":
      next = instr[1];
      break;
    case "jump_if": {
      const [, register, comparison, operand, target] = instr;
      if (compare(value(register), comparison, value(operand))) next = target;
      break;
    }
    case "critical":
      break;
  }
  return { pcs: state.pcs.with(thread, next), registers: state.registers.with(thread, registers), shared, holders };
}

export function isFinal(threads: Program, state: State): boolean {
  return threads.every((code, t) => state.pcs[t] === code.length);
}

/** Runs a schedule from the initial state; each thread in it must be enabled. */
export function replay(threads: Program, shared: Values, schedule: readonly number[]): State {
  return schedule.reduce((state, thread) => {
    if (!enabled(threads, state).includes(thread)) throw new RangeError(`thread ${thread} cannot run now`);
    return step(threads, state, thread);
  }, initialState(threads, shared));
}

/** An invariant: at most one thread is at a "critical" instruction. */
export function mutualExclusion(threads: Program): (state: State) => boolean {
  return (state) => threads.filter((code, t) => code[state.pcs[t]!]?.[0] === "critical").length <= 1;
}

/** Visits every reachable state once and reports shortest schedules to problems. */
export function explore(
  threads: Program,
  shared: Values,
  invariant: (state: State) => boolean = () => true,
  maxStates = 100_000,
): Report {
  validate(threads, shared);
  const report: Report = { states: 0, finals: [], violation: null, deadlock: null };
  const arrivals = new Map<string, Arrival | undefined>(); // how each state was first reached
  const queue: State[] = [];

  /** Checks a state when it is first reached, so the schedules found are shortest. */
  function admit(state: State, key: string, arrival?: Arrival): void {
    if (report.states === maxStates) throw new StateSpaceTooLarge(`more than ${maxStates} states`);
    report.states++;
    arrivals.set(key, arrival);
    queue.push(state);
    if (!invariant(state)) report.violation ??= scheduleTo(arrivals, key);
    if (isFinal(threads, state)) report.finals.push(state);
    else if (enabled(threads, state).length === 0) report.deadlock ??= scheduleTo(arrivals, key);
  }

  const start = initialState(threads, shared);
  admit(start, stateKey(start));
  for (const state of queue) { // also visits the states that are added on the way
    const from = stateKey(state);
    for (const thread of enabled(threads, state)) {
      try {
        const successor = step(threads, state, thread);
        const key = stateKey(successor);
        // admit checks maxStates, stores the arrival, looks for problems and adds to the queue
        if (!arrivals.has(key)) admit(successor, key, { from, thread });
      } catch (error) {
        if (!(error instanceof ProgramError)) throw error;
        report.violation ??= [...scheduleTo(arrivals, from), thread];
      }
    }
  }
  return report;
}

/** The key of the state before, and the thread that took the step. */
interface Arrival {
  from: string;
  thread: number;
}

function scheduleTo(arrivals: ReadonlyMap<string, Arrival | undefined>, key: string): number[] {
  const schedule: number[] = [];
  for (let arrival = arrivals.get(key); arrival; arrival = arrivals.get(arrival.from)) schedule.push(arrival.thread);
  return schedule.reverse();
}

function variableOf(instr: Instr): string | undefined {
  switch (instr[0]) {
    case "store":
      return instr[1];
    case "load":
    case "cas":
      return instr[2];
    default:
      return undefined;
  }
}

function targetOf(instr: Instr): number | undefined {
  switch (instr[0]) {
    case "jump":
      return instr[1];
    case "jump_if":
      return instr[4];
    default:
      return undefined;
  }
}

function compare(a: number, comparison: Comparison, b: number): boolean {
  switch (comparison) {
    case "==":
      return a === b;
    case "!=":
      return a !== b;
    case "<":
      return a < b;
    case ">=":
      return a >= b;
  }
}
