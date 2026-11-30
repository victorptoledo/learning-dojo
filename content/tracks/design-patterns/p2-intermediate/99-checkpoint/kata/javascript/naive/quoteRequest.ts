/** What is being quoted. */
export interface QuoteRequest {
  readonly customer: string;
  readonly product: string;
  readonly quantity: number;
  readonly unitCents: number;
  readonly vip: boolean;
  readonly coupon: string | null;
  readonly express: boolean;
}

/** The fields of a request; only the customer and the product are required. */
export interface QuoteRequestFields {
  customer: string;
  product: string;
  quantity?: number;
  unitCents?: number;
  vip?: boolean;
  coupon?: string | null;
  express?: boolean;
}

/**
 * Builds a validated, frozen request. Every value is named, so none can land in the wrong slot:
 * an options object does the builder's job.
 */
export function quoteRequest(fields: QuoteRequestFields): QuoteRequest {
  const request: QuoteRequest = {
    customer: fields.customer,
    product: fields.product,
    quantity: fields.quantity ?? 1,
    unitCents: fields.unitCents ?? 0,
    vip: fields.vip ?? false,
    coupon: fields.coupon ?? null,
    express: fields.express ?? false,
  };
  if (request.customer.trim() === "") throw new RangeError("customer is required");
  if (request.product.trim() === "") throw new RangeError("product is required");
  if (request.quantity < 1) throw new RangeError("quantity must be at least 1");
  if (request.unitCents < 0) throw new RangeError("unit price cannot be negative");
  return Object.freeze(request);
}
