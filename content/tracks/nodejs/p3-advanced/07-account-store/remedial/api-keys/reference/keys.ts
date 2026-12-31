import { createHash, randomBytes, timingSafeEqual } from "node:crypto";
import type { DatabaseSync } from "node:sqlite";

export function createSchema(db: DatabaseSync): void {
  db.exec(`CREATE TABLE api_keys (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    secret_hash BLOB NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0
  )`);
}

const sha256 = (text: string): Buffer => createHash("sha256").update(text).digest();

export class ApiKeys {
  #db: DatabaseSync;

  constructor(db: DatabaseSync) {
    this.#db = db;
  }

  issue(owner: string): string {
    const id = randomBytes(8).toString("hex");
    const secret = randomBytes(32).toString("hex");
    this.#db.prepare("INSERT INTO api_keys (id, owner, secret_hash) VALUES (?, ?, ?)").run(id, owner, sha256(secret));
    return `dojo_${id}_${secret}`;
  }

  #find(key: string): { id: string; owner: string } | null {
    const parts = /^dojo_([0-9a-f]{16})_([0-9a-f]{64})$/.exec(key);
    const [, id, secret] = parts ?? [];
    if (id === undefined || secret === undefined) return null;
    const row = this.#db.prepare("SELECT owner, secret_hash FROM api_keys WHERE id = ? AND revoked = 0").get(id);
    if (!row || !timingSafeEqual(sha256(secret), row["secret_hash"] as Uint8Array)) return null;
    return { id, owner: row["owner"] as string };
  }

  check(key: string): string | null {
    return this.#find(key)?.owner ?? null;
  }

  revoke(key: string): boolean {
    const found = this.#find(key);
    if (!found) return false;
    this.#db.prepare("UPDATE api_keys SET revoked = 1 WHERE id = ?").run(found.id);
    return true;
  }

  list(owner: string): string[] {
    const rows = this.#db.prepare("SELECT id FROM api_keys WHERE owner = ? AND revoked = 0 ORDER BY id").all(owner);
    return rows.map((row) => row["id"] as string);
  }
}
