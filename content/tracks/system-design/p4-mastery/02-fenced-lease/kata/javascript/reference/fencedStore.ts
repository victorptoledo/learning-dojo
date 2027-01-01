import { StaleTokenError } from "./lease.ts";

/** Storage that rejects writes from holders whose token has been superseded. */
export class FencedStore {
  private readonly data = new Map<string, string>();
  private highest = 0;

  write(key: string, value: string, token: number): void {
    if (token < this.highest) {
      throw new StaleTokenError(`token ${token} is older than ${this.highest}`);
    }
    this.highest = token;
    this.data.set(key, value);
  }

  read(key: string): string | undefined {
    return this.data.get(key);
  }

  /** The highest token seen (0 before any write). */
  highestToken(): number {
    return this.highest;
  }
}
