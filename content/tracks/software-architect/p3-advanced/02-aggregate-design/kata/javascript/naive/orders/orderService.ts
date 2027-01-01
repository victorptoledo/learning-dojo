import type { DomainEvent } from "./events.ts";
import { type OrderId, customerId, orderId } from "./ids.ts";
import { Money } from "./money.ts";
import { Order } from "./order.ts";
import { OrderRepository } from "./orderRepository.ts";

/** The application service: load, ask the aggregate, save, publish. No rules of its own. */
export class OrderService {
  readonly #orders: OrderRepository;
  readonly #publish: (event: DomainEvent) => void;

  constructor(orders: OrderRepository, publish: (event: DomainEvent) => void) {
    this.#orders = orders;
    this.#publish = publish;
  }

  create(id: string, customer: string, currency: string): OrderId {
    const order = new Order(orderId(id), customerId(customer), currency);
    this.#save(order);
    return order.id;
  }

  addLine(id: OrderId, sku: string, quantity: number, unitPrice: Money): void {
    this.#change(id, (order) => order.addLine(sku, quantity, unitPrice));
  }

  submit(id: OrderId): void {
    this.#change(id, (order) => order.submit());
  }

  cancel(id: OrderId, reason: string): void {
    this.#change(id, (order) => order.cancel(reason));
  }

  #change(id: OrderId, command: (order: Order) => void): void {
    const order = this.#orders.find(id);
    if (!order) throw new RangeError(`unknown order ${id}`);
    command(order);
    this.#save(order);
  }

  #save(order: Order): void {
    this.#orders.save(order);
    for (const event of order.pullEvents()) this.#publish(event);
  }
}
