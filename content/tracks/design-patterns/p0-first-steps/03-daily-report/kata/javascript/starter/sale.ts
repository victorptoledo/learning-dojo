/** One line of the till: a product sold on a day (YYYY-MM-DD), for an amount in cents. */
export interface Sale {
  readonly product: string;
  readonly day: string;
  readonly cents: number;
}
