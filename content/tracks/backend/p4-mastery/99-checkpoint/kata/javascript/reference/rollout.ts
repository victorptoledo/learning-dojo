import { crc32 } from "node:zlib";
import type { FlagStore } from "./flags.ts";

/** Decides whether a flag is on for a user. */
export class Rollout {
  readonly flags: FlagStore;

  constructor(flags: FlagStore) {
    this.flags = flags;
  }

  /** The same user always gets the same answer. */
  enabled(flag: string, user: string): boolean {
    const rule = this.flags.get(flag);
    if (!rule) return false;
    const bucket = crc32(`${flag}:${user}`) % 100; // a string is read as UTF-8
    return rule.allow.has(user) || bucket < rule.percent;
  }
}
