import type { Parcel } from "./parcel.ts";
import { accepts, type ShippingRule } from "./shippingRule.ts";
import { builtIn } from "./shippingRules.ts";

/** Looks up the rule for a method and applies it. New methods arrive as data, not as branches. */
export class ShippingCalculator {
  private readonly rules: ReadonlyMap<string, ShippingRule>;

  constructor(rules: ReadonlyMap<string, ShippingRule> = builtIn()) {
    this.rules = new Map(rules);
  }

  quoteCents(method: string | null, parcel: Parcel): number {
    const rule = this.rules.get(method ?? "");
    if (rule === undefined) {
      throw new RangeError(`unknown shipping method: ${method}`);
    }
    return rule(parcel);
  }

  methods(): string[] {
    return [...this.rules.keys()].sort();
  }

  /** A new calculator that also knows `method`; this one is unchanged. */
  with(method: string, rule: ShippingRule): ShippingCalculator {
    return new ShippingCalculator(new Map([...this.rules, [method, rule]]));
  }

  /** The method with the lowest price for the parcel, skipping methods that refuse it. */
  cheapest(parcel: Parcel): string {
    const offers = this.methods()
      .filter((name) => accepts(this.rules.get(name)!, parcel))
      .map((name) => ({ name, price: this.rules.get(name)!(parcel) }));
    if (offers.length === 0) {
      throw new RangeError("no method can ship this parcel");
    }
    return offers.reduce((best, offer) => (offer.price < best.price ? offer : best)).name;
  }
}
