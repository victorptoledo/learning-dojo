import type { Parcel } from "./parcel.ts";
import { accepts, type ShippingRule } from "./shippingRule.ts";
import { builtIn } from "./shippingRules.ts";

/**
 * Naive: the rules are functions now, but the calculator still finds one by comparing names
 * in a loop, a branch per method in disguise. The structure tests must catch it.
 */
export class ShippingCalculator {
  private readonly rules: ReadonlyMap<string, ShippingRule>;

  constructor(rules: ReadonlyMap<string, ShippingRule> = builtIn()) {
    this.rules = new Map(rules);
  }

  quoteCents(method: string | null, parcel: Parcel): number {
    for (const [name, rule] of this.rules) {
      if (name === method) {
        return rule(parcel);
      }
    }
    throw new RangeError(`unknown shipping method: ${method}`);
  }

  methods(): string[] {
    return [...this.rules.keys()].sort();
  }

  with(method: string, rule: ShippingRule): ShippingCalculator {
    return new ShippingCalculator(new Map([...this.rules, [method, rule]]));
  }

  cheapest(parcel: Parcel): string {
    let best: string | undefined;
    let bestPrice = Infinity;
    for (const name of this.methods()) {
      const rule = this.rules.get(name)!;
      if (accepts(rule, parcel) && rule(parcel) < bestPrice) {
        best = name;
        bestPrice = rule(parcel);
      }
    }
    if (best === undefined) {
      throw new RangeError("no method can ship this parcel");
    }
    return best;
  }
}
