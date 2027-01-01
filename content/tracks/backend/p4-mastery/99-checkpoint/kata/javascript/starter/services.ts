/**
 * The three services and their fakes, which live outside the process: a crash does not reset them.
 * Every call is idempotent by `sagaId`. Written for you.
 */

/** A service refused the step for a business reason (out of stock, card declined). */
export class StepFailed extends Error {
  override name = "StepFailed";
}

/**
 * Stands for the process dying in the middle of a saga (a deploy, an out-of-memory kill). It is not a
 * business failure: nothing should catch it. What was saved before it is all that a later run has.
 */
export class Crash extends Error {
  override name = "Crash";
}

export interface Inventory {
  /** Rejects with `StepFailed` when it is out of stock. */
  reserve(sagaId: string, sku: string, quantity: number): Promise<void>;
  /** Gives back what this saga reserved; nothing if it reserved nothing. */
  release(sagaId: string): Promise<void>;
}

export interface Payments {
  /** Rejects with `StepFailed` when the card is declined. */
  charge(sagaId: string, cents: number): Promise<void>;
  /** Gives back what this saga charged; nothing if it charged nothing. */
  refund(sagaId: string): Promise<void>;
}

export interface Shipping {
  /** Rejects with `StepFailed` when nobody can deliver there. */
  schedule(sagaId: string, address: string): Promise<void>;
}

export class FakeInventory implements Inventory {
  readonly stock = new Map([["BOOK", 100], ["LAMP", 2]]);
  readonly reservations = new Map<string, { readonly sku: string; readonly quantity: number }>();
  crashOnNextRelease = false;

  async reserve(sagaId: string, sku: string, quantity: number): Promise<void> {
    if (this.reservations.has(sagaId)) return;
    const available = this.stock.get(sku) ?? 0;
    if (available < quantity) throw new StepFailed("out of stock");
    this.stock.set(sku, available - quantity);
    this.reservations.set(sagaId, { sku, quantity });
  }

  async release(sagaId: string): Promise<void> {
    if (this.crashOnNextRelease) {
      this.crashOnNextRelease = false;
      throw new Crash("the process died while it released the stock");
    }
    const reservation = this.reservations.get(sagaId);
    if (!reservation) return;
    this.reservations.delete(sagaId);
    this.stock.set(reservation.sku, (this.stock.get(reservation.sku) ?? 0) + reservation.quantity);
  }
}

export class FakePayments implements Payments {
  readonly charges = new Map<string, number>();
  readonly refunded = new Set<string>();
  /** How many times `charge` was called. */
  calls = 0;
  declineNext = false;
  crashAfterNextCharge = false;

  async charge(sagaId: string, cents: number): Promise<void> {
    this.calls++;
    if (!this.charges.has(sagaId)) {
      if (this.declineNext) {
        this.declineNext = false;
        throw new StepFailed("card declined");
      }
      this.charges.set(sagaId, cents);
    }
    if (this.crashAfterNextCharge) {
      this.crashAfterNextCharge = false;
      throw new Crash("the process died after the card was charged");
    }
  }

  async refund(sagaId: string): Promise<void> {
    if (this.charges.has(sagaId)) this.refunded.add(sagaId);
  }

  /** The money kept: every charge that was not refunded. */
  get capturedCents(): number {
    return [...this.charges].reduce((sum, [id, cents]) => (this.refunded.has(id) ? sum : sum + cents), 0);
  }
}

/** Nobody can deliver to Atlantis. */
export class FakeShipping implements Shipping {
  readonly scheduled = new Map<string, string>();

  async schedule(sagaId: string, address: string): Promise<void> {
    if (address.includes("Atlantis")) throw new StepFailed("undeliverable");
    if (!this.scheduled.has(sagaId)) this.scheduled.set(sagaId, address);
  }
}
