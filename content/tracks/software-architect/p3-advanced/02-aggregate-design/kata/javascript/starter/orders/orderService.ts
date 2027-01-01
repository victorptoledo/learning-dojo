import { Order } from "./order.ts";
import { OrderRepository } from "./orderRepository.ts";

/** Where the rules live today: some of them, in some methods. */
export class OrderService {
  readonly #orders: OrderRepository;
  readonly #publish: (message: string) => void;

  constructor(orders: OrderRepository, publish: (message: string) => void) {
    this.#orders = orders;
    this.#publish = publish;
  }

  addLine(id: string, sku: string, quantity: number, unitPriceCents: number): void {
    const order = this.#load(id);
    if (order.status !== "draft") throw new Error(`order is ${order.status}`);
    order.totalCents += quantity * unitPriceCents;
    const line = order.lines.find((candidate) => candidate.sku === sku);
    if (line) line.quantity += quantity;
    else order.lines.push({ sku, quantity, unitPriceCents });
  }

  removeLine(id: string, sku: string): void {
    const order = this.#load(id);
    order.lines = order.lines.filter((line) => line.sku !== sku);
  }

  submit(id: string): void {
    const order = this.#load(id);
    order.status = "submitted";
    this.#publish(`submitted ${id} for ${order.customer.name}`);
  }

  #load(id: string): Order {
    const order = this.#orders.find(id);
    if (!order) throw new RangeError(`unknown order ${id}`);
    return order;
  }
}
