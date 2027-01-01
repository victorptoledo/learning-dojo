/** What a session has seen of one partition: the epoch it saw it in and the log position. */
export interface Token {
  readonly epoch: number;
  readonly position: number;
}

/** A client's session: one token per partition it has written to or read from. */
export class Session {
  private readonly tokens = new Map<number, Token>();

  /** The token of a partition, or undefined if the session has not touched it yet. */
  token(partition: number): Token | undefined {
    return this.tokens.get(partition);
  }

  /** Replaces the token of a partition. The store decides what the new token is. */
  advance(partition: number, token: Token): void {
    this.tokens.set(partition, token);
  }
}
