export type AskProblem = "missing" | "timeout" | "failed" | "not-json";

export class AskError extends Error {
  readonly kind: AskProblem;

  constructor(kind: AskProblem, message: string) {
    super(message);
    this.name = "AskError";
    this.kind = kind;
  }
}

export function askJson(
  command: string,
  args: readonly string[],
  { timeoutMs = 5000 }: { timeoutMs?: number } = {},
): Promise<unknown> {
  throw new Error("todo: write askJson()");
}
