/** A priced quote: who it is for, the final amount in cents and the adjustments applied, in order. */
export interface Quote {
  readonly customer: string;
  readonly cents: number;
  readonly adjustments: readonly string[];
}

/** A copy of `quote` with a new amount and one more adjustment. */
export function adjusted(quote: Quote, newCents: number, adjustment: string): Quote {
  return { customer: quote.customer, cents: newCents, adjustments: [...quote.adjustments, adjustment] };
}
