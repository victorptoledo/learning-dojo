import { AsyncLocalStorage } from "node:async_hooks";

export interface Audit {
  runAs<T>(user: string, work: () => T): T;
  log(action: string): void;
}

export function createAudit(write: (line: string) => void): Audit {
  const current = new AsyncLocalStorage<string>();
  return {
    runAs: (user, work) => current.run(user, work),
    log: (action) => write(`${current.getStore() ?? "system"}: ${action}`),
  };
}

export interface Resource {
  name: string;
  close(): void | Promise<void>;
}

export type CloseResult = { name: string; ok: true } | { name: string; ok: false; reason: string };

async function closeOne({ name, close }: Resource, timeoutMs: number): Promise<CloseResult> {
  const timeout = Promise.withResolvers<never>();
  const timer = setTimeout(() => timeout.reject(new Error(`timed out after ${timeoutMs} ms`)), timeoutMs);
  try {
    await Promise.race([close(), timeout.promise]);
    return { name, ok: true };
  } catch (error) {
    return { name, ok: false, reason: error instanceof Error ? error.message : String(error) };
  } finally {
    clearTimeout(timer);
  }
}

export async function closeAll(resources: readonly Resource[], timeoutMs: number): Promise<CloseResult[]> {
  const results: CloseResult[] = [];
  for (const resource of resources.toReversed()) results.push(await closeOne(resource, timeoutMs));
  return results;
}
