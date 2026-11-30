// Type-level tests: each `// test:` section passes when tsc finds no error in it.
import type { Cancelled, Created, Delivered, OrderState, Paid, Shipped } from "../orderState.ts";

type Equal<A, B> = (<T>() => T extends A ? 1 : 2) extends <T>() => T extends B ? 1 : 2 ? true : false;
type Expect<T extends true> = T;

// test: the state is a closed union of the five classes
export type ClosedUnion = Expect<Equal<OrderState, Created | Paid | Shipped | Delivered | Cancelled>>;

// test: each state names itself with a literal type
export type LiteralNames = Expect<Equal<OrderState["name"], "created" | "paid" | "shipped" | "delivered" | "cancelled">>;

// test: a state carries only its own data
export type OwnData = Expect<Equal<keyof Shipped & ("tracking" | "totalCents" | "reason"), "tracking">>;
