import type { Lease } from "./lease.ts";

/** Hands out expiring leases with strictly increasing fencing tokens. Times are in milliseconds. */
export class LeaseManager {
  constructor(leaseDuration: number, now: () => number) {
    throw new Error("todo lease manager");
  }

  /** A new lease with the next token, or undefined while any lease is live. */
  tryAcquire(owner: string): Lease | undefined {
    throw new Error("todo try acquire");
  }

  /** Extends the live lease and keeps its token. */
  renew(lease: Lease): Lease | undefined {
    throw new Error("todo renew");
  }

  /** Ends the live lease; false when `lease` is not the live one. */
  release(lease: Lease): boolean {
    throw new Error("todo release");
  }

  /** The live lease, if any. */
  current(): Lease | undefined {
    throw new Error("todo current");
  }

  /** True only for the live lease, and only until `margin` before it expires. */
  isSafeToAct(lease: Lease, margin: number): boolean {
    throw new Error("todo is safe to act");
  }
}
