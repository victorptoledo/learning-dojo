import type { DatabaseSync } from "node:sqlite";

export function createSchema(db: DatabaseSync): void {
  db.exec(`CREATE TABLE api_keys (
    id TEXT PRIMARY KEY,
    owner TEXT NOT NULL,
    secret_hash BLOB NOT NULL,
    revoked INTEGER NOT NULL DEFAULT 0
  )`);
}

export class ApiKeys {
  constructor(db: DatabaseSync) {
    throw new Error("todo: keep the database");
  }

  issue(owner: string): string {
    throw new Error("todo: write issue()");
  }

  check(key: string): string | null {
    throw new Error("todo: write check()");
  }

  revoke(key: string): boolean {
    throw new Error("todo: write revoke()");
  }

  list(owner: string): string[] {
    throw new Error("todo: write list()");
  }
}
