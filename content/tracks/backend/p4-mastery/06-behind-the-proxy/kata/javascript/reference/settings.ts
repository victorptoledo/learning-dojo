import { inspect } from "node:util";
import { Cidr } from "./cidr.ts";
import { splitValues } from "./forwarding.ts";
import { ConfigError } from "./models.ts";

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
    const problems: string[] = [];
    const read = (name: string) => env[name]?.trim() || undefined;
    const readNumber = (name: string, fallback: number, min: number, max: number): number => {
      const text = read(name);
      if (text === undefined) return fallback;
      const number = Number(text);
      if (!/^\d+$/.test(text) || number < min || number > max) {
        problems.push(`${name} must be a number from ${min} to ${max}, got "${text}"`);
      }
      return number;
    };

    const port = readNumber("PORT", 8080, 1, 65535);
    const databaseUrl = read("DATABASE_URL");
    if (databaseUrl === undefined) problems.push("DATABASE_URL is required");
    else if (!/^postgres(ql)?:\/\//.test(databaseUrl)) {
      problems.push("DATABASE_URL must be a postgres:// or postgresql:// URL");
    }
    const level = read("LOG_LEVEL") ?? "INFO";
    const logLevel = LEVELS.find((known) => known === level.toUpperCase());
    if (!logLevel) problems.push(`LOG_LEVEL must be one of ${LEVELS.join(", ")}, got "${level}"`);
    const trustedProxies: Cidr[] = [];
    for (const entry of splitValues(read("TRUSTED_PROXIES"))) {
      try {
        trustedProxies.push(Cidr.parse(entry));
      } catch {
        problems.push(`TRUSTED_PROXIES has an invalid entry "${entry}"`);
      }
    }
    const shutdownGraceSeconds = readNumber("SHUTDOWN_GRACE_SECONDS", 20, 0, 300);
    if (problems.length > 0 || !databaseUrl || !logLevel) throw new ConfigError(problems);
    return new Settings({ port, databaseUrl, logLevel, trustedProxies, shutdownGraceSeconds });
  }

  /** Without the database password, so that it is safe to log. */
  toString(): string {
    // [^/]* is greedy: it goes on to the last @ before the path.
    const url = this.databaseUrl.replace(/(:\/\/[^:/@]*:)[^/]*@/, "$1***@");
    return `Settings(port=${this.port}, databaseUrl=${url}, logLevel=${this.logLevel})`;
  }

  /** What console.log shows. */
  [inspect.custom](): string {
    return this.toString();
  }
}
