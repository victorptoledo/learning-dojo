/** A priced quote: who it is for, the final amount in cents and the adjustments applied, in order. */
export interface Quote {
  readonly customer: string;
  readonly cents: number;
  readonly adjustments: readonly string[];
}
