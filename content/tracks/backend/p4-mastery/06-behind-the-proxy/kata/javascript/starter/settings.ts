import type { Cidr } from "./cidr.ts";

const LEVELS = ["DEBUG", "INFO", "WARN", "ERROR"] as const;
export type LogLevel = (typeof LEVELS)[number];

/** Like `process.env`. */
export type Env = Readonly<Record<string, string | undefined>>;

interface Values {
  readonly port: number;
  readonly databaseUrl: string;
  readonly logLevel: LogLevel;
  readonly trustedProxies: readonly Cidr[];
  readonly shutdownGraceSeconds: number;
}

/** The configuration of the service, read once from the environment. */
export class Settings implements Values {
  readonly port: number;
  readonly databaseUrl: string;
  readonly logLevel: LogLevel;
  readonly trustedProxies: readonly Cidr[];
  readonly shutdownGraceSeconds: number;

  constructor(values: Values) {
    this.port = values.port;
    this.databaseUrl = values.databaseUrl;
    this.logLevel = values.logLevel;
    this.trustedProxies = values.trustedProxies;
    this.shutdownGraceSeconds = values.shutdownGraceSeconds;
  }

  /** The settings, or one `ConfigError` with every problem. */
  static fromEnv(env: Env): Settings {
    throw new Error(`todo read and check ${Object.keys(env)}: the levels are ${LEVELS}`);
  }

  // TODO: String(settings) and console.log(settings) must not show the database password.
}
