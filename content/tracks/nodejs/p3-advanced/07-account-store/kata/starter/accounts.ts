import type { DatabaseSync } from "node:sqlite";

export type AuthErrorCode = "invalid-email" | "weak-password" | "email-taken" | "invalid-credentials";

export class AuthError extends Error {
  readonly code: AuthErrorCode;

  constructor(code: AuthErrorCode) {
    super(code);
    this.name = "AuthError";
    this.code = code;
  }
}

/** `scrypt$16384$8$1$<salt base64>$<hash base64>`, with a fresh 16-byte salt. */
export function hashPassword(password: string): string {
  return password; // Yours: never store a password as it is.
}

/** True when password matches stored; false for a wrong password or a malformed stored value. */
export function verifyPassword(password: string, stored: string): boolean {
  return password === stored;
}

export interface User {
  id: number;
  email: string;
}

export interface AccountsOptions {
  now?: () => number;
  sessionTtlMs?: number;
}

export class Accounts {
  readonly #db: DatabaseSync;
  readonly #now: () => number;
  readonly #ttl: number;

  constructor(db: DatabaseSync, options: AccountsOptions = {}) {
    this.#db = db;
    this.#now = options.now ?? Date.now;
    this.#ttl = options.sessionTtlMs ?? 60 * 60 * 1000;
  }

  register(email: string, password: string): number {
    const result = this.#db
      .prepare("INSERT INTO users (email, password_hash) VALUES (?, ?)")
      .run(email, hashPassword(password));
    return Number(result.lastInsertRowid);
  }

  login(email: string, password: string): string {
    throw new AuthError("invalid-credentials"); // Yours
  }

  authenticate(token: string): User | null {
    return null; // Yours
  }

  logout(token: string): void {
    // Yours
  }

  changePassword(userId: number, oldPassword: string, newPassword: string): void {
    // Yours
  }

  /** Here only so the starter compiles with noUnusedLocals; remove it. */
  protected settings(): number {
    return this.#now() + this.#ttl;
  }
}
