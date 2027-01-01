/** What a token says: who (`sub`), until when (`exp`) and with which roles. Written for you. */
export interface Claims {
  readonly subject: string;
  readonly expiresAt: Date;
  readonly roles: readonly string[];
}

export type Reason = "malformed" | "unsupported algorithm" | "bad signature" | "expired";

/** A token was refused. */
export class InvalidToken extends Error {
  readonly reason: Reason;

  constructor(reason: Reason) {
    super(reason);
    this.reason = reason;
  }
}
