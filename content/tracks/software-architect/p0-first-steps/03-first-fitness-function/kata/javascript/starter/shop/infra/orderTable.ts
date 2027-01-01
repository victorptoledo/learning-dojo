/** The shape the order table stores. Do not change it. */
export interface OrderRow {
  readonly id: string;
  readonly lineCount: number;
  readonly totalEuroCents: number;
}

/** An in-memory stand-in for the orders table. Do not change it. */
export class OrderTable {
  readonly #rows: OrderRow[] = [];

  insert(row: OrderRow): void {
    if (this.find(row.id)) throw new RangeError(`duplicate order ${row.id}`);
    this.#rows.push(row);
  }

  find(id: string): OrderRow | undefined {
    return this.#rows.find((row) => row.id === id);
  }

  all(): OrderRow[] {
    return [...this.#rows];
  }
}
