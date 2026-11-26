import { Cancelled, Created, Delivered, type OrderState, Paid, Shipped } from "./orderState.ts";

/**
 * Naive: the states are classes and the transitions are delegated, but describe() asks the
 * state what it is with instanceof. The structure tests must catch it.
 */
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
    const state = this.current;
    if (state instanceof Paid) return `${this.id}: paid ${money(state.totalCents)}`;
    if (state instanceof Shipped) return `${this.id}: shipped with ${state.tracking}`;
    if (state instanceof Delivered) return `${this.id}: delivered with ${state.tracking}`;
    if (state instanceof Cancelled) return `${this.id}: cancelled (${state.reason}), refunded ${money(state.refundedCents)}`;
    return `${this.id}: created`;
  }

  private moveTo(next: OrderState): void {
    this.current = next;
    this.past.push(next);
  }
}

function money(cents: number): string {
  return `${Math.trunc(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}
