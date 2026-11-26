import type { Account } from "../domain/model.ts";

/** The accounts, in a global map that every module reads and writes directly. */
export const ACCOUNTS = new Map<string, Account>();
