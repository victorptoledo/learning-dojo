import { IllegalTransitionError } from "./errors.ts";

/**
 * An order and its life cycle: created, paid, shipped, delivered, or cancelled. The status is
 * a string, every method re-checks it, and the fields that only make sense in one status (the
 * tracking number, the refund) sit next to each other whether they apply or not.
 */
export class Order {
  private readonly id: string;
  private readonly totalCents: number;
  private currentStatus = "CREATED";
  private trackingNumber: string | undefined;
  private cancelReason: string | undefined;
  private refundedCents = 0;

  constructor(id: string, totalCents: number) {
    this.id = id;
    this.totalCents = totalCents;
  }

  pay(): void {
    if (this.currentStatus !== "CREATED") {
      throw new IllegalTransitionError(`cannot pay an order that is ${this.currentStatus.toLowerCase()}`);
    }
    this.currentStatus = "PAID";
  }

  ship(tracking: string): void {
    if (this.currentStatus !== "PAID") {
      throw new IllegalTransitionError(`cannot ship an order that is ${this.currentStatus.toLowerCase()}`);
    }
    if (tracking.trim() === "") {
      throw new RangeError("a shipment needs a tracking number");
    }
    this.trackingNumber = tracking;
    this.currentStatus = "SHIPPED";
  }

  deliver(): void {
    if (this.currentStatus !== "SHIPPED") {
      throw new IllegalTransitionError(`cannot deliver an order that is ${this.currentStatus.toLowerCase()}`);
    }
    this.currentStatus = "DELIVERED";
  }

  cancel(reason: string): void {
    if (this.currentStatus === "CREATED") {
      this.refundedCents = 0;
    } else if (this.currentStatus === "PAID") {
      this.refundedCents = this.totalCents;
    } else {
      throw new IllegalTransitionError(`cannot cancel an order that is ${this.currentStatus.toLowerCase()}`);
    }
    this.cancelReason = reason;
    this.currentStatus = "CANCELLED";
  }

  status(): string {
    return this.currentStatus;
  }

  describe(): string {
    if (this.currentStatus === "CREATED") {
      return `${this.id}: created`;
    } else if (this.currentStatus === "PAID") {
      return `${this.id}: paid ${money(this.totalCents)}`;
    } else if (this.currentStatus === "SHIPPED") {
      return `${this.id}: shipped with ${this.trackingNumber}`;
    } else if (this.currentStatus === "DELIVERED") {
      return `${this.id}: delivered with ${this.trackingNumber}`;
    }
    return `${this.id}: cancelled (${this.cancelReason}), refunded ${money(this.refundedCents)}`;
  }
}

function money(cents: number): string {
  return `${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}
