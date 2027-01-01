export interface OrderLine {
  readonly sku: string;
  quantity: number;
  readonly unitPriceCents: number;
}
