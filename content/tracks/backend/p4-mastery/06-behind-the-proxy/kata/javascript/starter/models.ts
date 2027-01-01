/** Who really sent a request: the client's address, the scheme it used and the host it asked for. */
export interface ClientInfo {
  readonly ip: string;
  readonly scheme: "http" | "https";
  readonly host: string | null;
}

/** Every configuration problem, so one restart fixes them all. */
export class ConfigError extends Error {
  override name = "ConfigError";
  readonly problems: readonly string[];

  constructor(problems: readonly string[]) {
    super(problems.join("; "));
    this.problems = problems;
  }
}
