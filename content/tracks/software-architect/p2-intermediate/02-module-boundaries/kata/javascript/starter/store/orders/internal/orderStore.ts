/** Remembers how heavy each order is. */
export class OrderStore {
  readonly #weights = new Map<string, number>();

  record(orderId: string, weightGrams: number): void {
    this.#weights.set(orderId, weightGrams);
  }

  weightOf(orderId: string): number {
    const weight = this.#weights.get(orderId);
    if (weight === undefined) throw new RangeError(`unknown order ${orderId}`);
    return weight;
  }
}
