/** Storage that rejects writes from holders whose token has been superseded. */
export class FencedStore {
  write(key: string, value: string, token: number): void {
    throw new Error("todo write");
  }

  read(key: string): string | undefined {
    throw new Error("todo read");
  }

  /** The highest token seen (0 before any write). */
  highestToken(): number {
    throw new Error("todo highest token");
  }
}
