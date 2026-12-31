/** One cache server. Every method may reject with ShardUnavailableError. */
export interface Shard {
  put(key: string, value: string): Promise<void>;
  get(key: string): Promise<string | undefined>;
  /** The health check: true when the shard can serve again. */
  ping(): Promise<boolean>;
}

/** A shard that cannot serve (a timeout, a refused connection). */
export class ShardUnavailableError extends Error {
  override readonly name = "ShardUnavailableError";
}

/** No replica of a key accepted a write. */
export class UnavailableError extends Error {
  override readonly name = "UnavailableError";
}
