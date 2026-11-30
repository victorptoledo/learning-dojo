import { Created, type OrderState } from "./orderState.ts";

/** An order delegates every transition to its current state and keeps the states it went through. */
export class Order {
  private readonly id: string;
  private current: OrderState;
  private readonly past: OrderState[] = [];

  constructor(id: string, totalCents: number) {
    this.id = id;
    this.current = new Created(totalCents);
    this.past.push(this.current);
  }

  pay(): void {
    this.moveTo(this.current.pay());
  }

  ship(tracking: string): void {
    this.moveTo(this.current.ship(tracking));
  }

  deliver(): void {
    this.moveTo(this.current.deliver());
  }

  cancel(reason: string): void {
    this.moveTo(this.current.cancel(reason));
  }

  state(): OrderState {
    return this.current;
  }

  history(): readonly OrderState[] {
    return [...this.past];
  }

  status(): string {
    return this.current.name.toUpperCase();
  }

  describe(): string {
    return `${this.id}: ${describeState(this.current)}`;
  }

  private moveTo(next: OrderState): void {
    this.current = next;
    this.past.push(next);
  }
}

/** The switch is exhaustive: add a state to the union and tsc points here. */
function describeState(state: OrderState): string {
  switch (state.name) {
    case "created":
      return "created";
    case "paid":
      return `paid ${money(state.totalCents)}`;
    case "shipped":
      return `shipped with ${state.tracking}`;
    case "delivered":
      return `delivered with ${state.tracking}`;
    case "cancelled":
      return `cancelled (${state.reason}), refunded ${money(state.refundedCents)}`;
  }
}

function money(cents: number): string {
  return `${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}
