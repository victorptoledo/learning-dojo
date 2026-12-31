import type { CustomerId, OrderId } from "./ids.ts";
import { Money } from "./money.ts";

/** What happened to an order, in the past tense. */
export type DomainEvent =
  | { readonly type: "OrderSubmitted"; readonly orderId: OrderId; readonly customerId: CustomerId; readonly total: Money }
  | { readonly type: "OrderCancelled"; readonly orderId: OrderId; readonly reason: string };
