import { execFile } from "node:child_process";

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
  return new Promise((resolve, reject) => {
    const child = execFile(command, args, { timeout: timeoutMs, killSignal: "SIGKILL" }, (error, stdout, stderr) => {
      if (error?.code === "ENOENT") {
        reject(new AskError("missing", `${command} is not installed`));
      } else if (error?.killed) {
        reject(new AskError("timeout", `${command} took longer than ${timeoutMs} ms`));
      } else if (error) {
        const reason = stderr.trim().split("\n").at(-1)?.trim() ?? "";
        reject(new AskError("failed", `${command} failed with code ${error.code}: ${reason}`));
      } else {
        try {
          resolve(JSON.parse(stdout));
        } catch {
          reject(new AskError("not-json", `${command} did not print JSON`));
        }
      }
    });
    child.stdin?.end();
  });
}
