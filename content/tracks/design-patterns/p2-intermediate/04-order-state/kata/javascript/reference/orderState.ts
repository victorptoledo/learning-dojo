// The state of an order. Each state is a class that carries only the data that exists in
// that state and overrides only the transitions it allows; the base class refuses the rest.
import { IllegalTransitionError } from "./errors.ts";

abstract class BaseState {
  abstract readonly name: string;

  pay(): OrderState {
    throw this.refused("pay");
  }

  ship(_tracking: string): OrderState {
    throw this.refused("ship");
  }

  deliver(): OrderState {
    throw this.refused("deliver");
  }

  cancel(_reason: string): OrderState {
    throw this.refused("cancel");
  }

  private refused(action: string): IllegalTransitionError {
    return new IllegalTransitionError(`cannot ${action} an order that is ${this.name}`);
  }
}

export class Created extends BaseState {
  readonly name = "created";
  readonly totalCents: number;

  constructor(totalCents: number) {
    super();
    this.totalCents = totalCents;
  }

  override pay(): OrderState {
    return new Paid(this.totalCents);
  }

  override cancel(reason: string): OrderState {
    return new Cancelled(reason, 0);
  }
}

export class Paid extends BaseState {
  readonly name = "paid";
  readonly totalCents: number;

  constructor(totalCents: number) {
    super();
    this.totalCents = totalCents;
  }

  override ship(tracking: string): OrderState {
    if (tracking.trim() === "") {
      throw new RangeError("a shipment needs a tracking number");
    }
    return new Shipped(tracking);
  }

  override cancel(reason: string): OrderState {
    return new Cancelled(reason, this.totalCents);
  }
}

export class Shipped extends BaseState {
  readonly name = "shipped";
  readonly tracking: string;

  constructor(tracking: string) {
    super();
    this.tracking = tracking;
  }

  override deliver(): OrderState {
    return new Delivered(this.tracking);
  }
}

export class Delivered extends BaseState {
  readonly name = "delivered";
  readonly tracking: string;

  constructor(tracking: string) {
    super();
    this.tracking = tracking;
  }
}

export class Cancelled extends BaseState {
  readonly name = "cancelled";
  readonly reason: string;
  readonly refundedCents: number;

  constructor(reason: string, refundedCents: number) {
    super();
    this.reason = reason;
    this.refundedCents = refundedCents;
  }
}

/** Every state an order can be in, and nothing else. */
export type OrderState = Created | Paid | Shipped | Delivered | Cancelled;
