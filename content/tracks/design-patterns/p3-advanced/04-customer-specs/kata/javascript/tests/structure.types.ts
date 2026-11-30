// Type-level tests: each `// test:` section passes when tsc finds no error in it.
import type { CustomerSpec } from "../customerSpec.ts";

type Equal<A, B> = (<T>() => T extends A ? 1 : 2) extends <T>() => T extends B ? 1 : 2 ? true : false;
type Expect<T extends true> = T;

// test: the spec is a closed union of six kinds
export type SixKinds = Expect<Equal<CustomerSpec["kind"], "active" | "inCountry" | "minOrders" | "and" | "or" | "not">>;

// test: a combinator holds other specs
export type Holds = Expect<Equal<Extract<CustomerSpec, { kind: "not" }>["spec"], CustomerSpec>>;
