import type { Lease } from "./lease.ts";

/** Hands out expiring leases with strictly increasing fencing tokens. Times are in milliseconds. */
export class LeaseManager {
  private readonly leaseDuration: number;
  private readonly now: () => number;
  private live: Lease | undefined;
  private lastToken = 0;

  constructor(leaseDuration: number, now: () => number) {
    if (leaseDuration <= 0) {
      throw new RangeError("a lease must last a positive time");
    }
    this.leaseDuration = leaseDuration;
    this.now = now;
  }

  /** A new lease with the next token, or undefined while any lease is live. */
  tryAcquire(owner: string): Lease | undefined {
    const now = this.now();
    if (this.liveAt(now) !== undefined) {
      return undefined;
    }
    this.live = { owner, token: ++this.lastToken, expiresAt: now + this.leaseDuration };
    return this.live;
  }

  /** Extends the live lease and keeps its token. */
  renew(lease: Lease): Lease | undefined {
    const now = this.now();
    if (!this.isCurrent(lease, now)) {
      return undefined;
    }
    this.live = { ...lease, expiresAt: now + this.leaseDuration };
    return this.live;
  }

  /** Ends the live lease; false when `lease` is not the live one. */
  release(lease: Lease): boolean {
    if (!this.isCurrent(lease, this.now())) {
      return false;
    }
    this.live = undefined;
    return true;
  }

  /** The live lease, if any. */
  current(): Lease | undefined {
    return this.liveAt(this.now());
  }

  /** True only for the live lease, and only until `margin` before it expires. */
  isSafeToAct(lease: Lease, margin: number): boolean {
    const now = this.now();
    const live = this.liveAt(now);
    return live?.token === lease.token && now < live.expiresAt - margin;
  }

  private liveAt(now: number): Lease | undefined {
    return this.live !== undefined && now < this.live.expiresAt ? this.live : undefined;
  }

  private isCurrent(lease: Lease, now: number): boolean {
    return this.liveAt(now)?.token === lease.token;
  }
}
