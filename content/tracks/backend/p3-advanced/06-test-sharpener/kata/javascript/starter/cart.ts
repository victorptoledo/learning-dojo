/** What is being bought, and by whom. Written for you. */

export type Tier = "STANDARD" | "GOLD";

export interface Line {
  readonly sku: string;
  readonly unitCents: number;
  readonly quantity: number;
}
