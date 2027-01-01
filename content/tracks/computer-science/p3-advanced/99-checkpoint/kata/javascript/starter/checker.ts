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
  throw new Error("todo write validate()");
}

export function initialState(threads: Program, shared: Values): State {
  throw new Error("todo write initialState()");
}

/** The threads that can take a step: not finished, and not waiting for a lock. */
export function enabled(threads: Program, state: State): number[] {
  throw new Error("todo write enabled()");
}

/** The state after one atomic step of a thread. The given state is not changed. */
export function step(threads: Program, state: State, thread: number): State {
  throw new Error("todo write step()");
}

export function isFinal(threads: Program, state: State): boolean {
  throw new Error("todo write isFinal()");
}

/** Runs a schedule from the initial state; each thread in it must be enabled. */
export function replay(threads: Program, shared: Values, schedule: readonly number[]): State {
  throw new Error("todo write replay()");
}

/** An invariant: at most one thread is at a "critical" instruction. */
export function mutualExclusion(threads: Program): (state: State) => boolean {
  throw new Error("todo write mutualExclusion()");
}

/** Visits every reachable state once and reports shortest schedules to problems. */
export function explore(
  threads: Program,
  shared: Values,
  invariant: (state: State) => boolean = () => true,
  maxStates = 100_000,
): Report {
  throw new Error("todo write explore()");
}
