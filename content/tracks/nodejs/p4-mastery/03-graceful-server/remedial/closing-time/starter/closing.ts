export interface Audit {
  runAs<T>(user: string, work: () => T): T;
  log(action: string): void;
}

export function createAudit(write: (line: string) => void): Audit {
  throw new Error("todo: write createAudit()");
}

export interface Resource {
  name: string;
  close(): void | Promise<void>;
}

export type CloseResult = { name: string; ok: true } | { name: string; ok: false; reason: string };

export async function closeAll(resources: readonly Resource[], timeoutMs: number): Promise<CloseResult[]> {
  throw new Error("todo: write closeAll()");
}
