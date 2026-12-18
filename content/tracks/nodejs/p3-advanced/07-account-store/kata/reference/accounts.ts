import { createHash, randomBytes, scryptSync, timingSafeEqual } from "node:crypto";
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

const N = 16384;
const R = 8;
const P = 1;
const KEY_LENGTH = 32;

/** `scrypt$16384$8$1$<salt base64>$<hash base64>`, with a fresh 16-byte salt. */
export function hashPassword(password: string): string {
  const salt = randomBytes(16);
  const hash = scryptSync(password, salt, KEY_LENGTH, { N, r: R, p: P });
  return ["scrypt", N, R, P, salt.toString("base64"), hash.toString("base64")].join("$");
}

/** True when password matches stored; false for a wrong password or a malformed stored value. */
export function verifyPassword(password: string, stored: string): boolean {
  const parts = stored.split("$");
  if (parts.length !== 6 || parts[0] !== "scrypt") {
    return false;
  }
  const [n, r, p] = parts.slice(1, 4).map(Number);
  const salt = Buffer.from(parts[4] ?? "", "base64");
  const expected = Buffer.from(parts[5] ?? "", "base64");
  if (!n || !r || !p || salt.length === 0 || expected.length === 0) {
    return false;
  }
  try {
    const actual = scryptSync(password, salt, expected.length, { N: n, r, p });
    return timingSafeEqual(actual, expected);
  } catch {
    return false;
  }
}

const sha256 = (text: string): string => createHash("sha256").update(text).digest("hex");

// Verified against when the e-mail is unknown, so both failures take about as long.
const DUMMY_HASH = hashPassword("not a real password");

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
    const normalised = email.trim().toLowerCase();
    if (!/^[^\s@]+@[^\s@]+$/.test(normalised)) {
      throw new AuthError("invalid-email");
    }
    if (password.length < 12) {
      throw new AuthError("weak-password");
    }
    try {
      const result = this.#db
        .prepare("INSERT INTO users (email, password_hash) VALUES (?, ?)")
        .run(normalised, hashPassword(password));
      return Number(result.lastInsertRowid);
    } catch (error) {
      if (error instanceof Error && /UNIQUE constraint failed/.test(error.message)) {
        throw new AuthError("email-taken");
      }
      throw error;
    }
  }

  login(email: string, password: string): string {
    const row = this.#db
      .prepare("SELECT id, password_hash FROM users WHERE email = ?")
      .get(email.trim().toLowerCase()) as { id: number; password_hash: string } | undefined;
    const ok = verifyPassword(password, row?.password_hash ?? DUMMY_HASH);
    if (!row || !ok) {
      throw new AuthError("invalid-credentials");
    }
    const token = randomBytes(32).toString("base64url");
    this.#db
      .prepare("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)")
      .run(sha256(token), row.id, this.#now() + this.#ttl);
    return token;
  }

  authenticate(token: string): User | null {
    const tokenHash = sha256(token);
    const row = this.#db
      .prepare(
        "SELECT users.id AS id, users.email AS email, sessions.expires_at AS expires_at " +
          "FROM sessions JOIN users ON users.id = sessions.user_id WHERE sessions.token_hash = ?",
      )
      .get(tokenHash) as { id: number; email: string; expires_at: number } | undefined;
    if (!row) {
      return null;
    }
    if (row.expires_at <= this.#now()) {
      this.#db.prepare("DELETE FROM sessions WHERE token_hash = ?").run(tokenHash);
      return null;
    }
    return { id: Number(row.id), email: row.email };
  }

  logout(token: string): void {
    this.#db.prepare("DELETE FROM sessions WHERE token_hash = ?").run(sha256(token));
  }

  changePassword(userId: number, oldPassword: string, newPassword: string): void {
    const row = this.#db.prepare("SELECT password_hash FROM users WHERE id = ?").get(userId) as
      | { password_hash: string }
      | undefined;
    if (!row || !verifyPassword(oldPassword, row.password_hash)) {
      throw new AuthError("invalid-credentials");
    }
    if (newPassword.length < 12) {
      throw new AuthError("weak-password");
    }
    this.#db.exec("BEGIN");
    try {
      this.#db.prepare("UPDATE users SET password_hash = ? WHERE id = ?").run(hashPassword(newPassword), userId);
      this.#db.prepare("DELETE FROM sessions WHERE user_id = ?").run(userId);
      this.#db.exec("COMMIT");
    } catch (error) {
      this.#db.exec("ROLLBACK");
      throw error;
    }
  }
}
