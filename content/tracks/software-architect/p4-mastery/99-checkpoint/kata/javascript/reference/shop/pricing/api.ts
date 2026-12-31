// The port: everything the rest of the shop needs to know about pricing.

export type Category = "books" | "electronics" | "grocery";

export interface PriceRequest {
  readonly category: Category;
  readonly unitPriceCents: number;
  readonly quantity: number;
  readonly member: boolean;
}

export interface Pricing {
  /** The price of one cart line, in cents. */
  priceCents(request: PriceRequest): number;
}
