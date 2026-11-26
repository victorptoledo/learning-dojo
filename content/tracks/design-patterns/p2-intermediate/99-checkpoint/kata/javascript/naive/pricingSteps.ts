// The built-in pricing rules. Each step takes the request and the quote so far and returns the
// quote unchanged or adjusted.
import { adjusted, type Quote } from "./quote.ts";
import type { QuoteRequest } from "./quoteRequest.ts";

export type PricingStep = (request: QuoteRequest, quote: Quote) => Quote;

export const bulkDiscount: PricingStep = (request, quote) =>
  request.quantity >= 10 ? adjusted(quote, quote.cents - Math.floor((quote.cents * 5) / 100), "bulk -5%") : quote;

export const vipDiscount: PricingStep = (request, quote) =>
  request.vip ? adjusted(quote, quote.cents - Math.floor((quote.cents * 10) / 100), "vip -10%") : quote;

export const coupon: PricingStep = (request, quote) =>
  request.coupon === "SAVE5" ? adjusted(quote, Math.max(0, quote.cents - 500), "coupon SAVE5") : quote;

export const expressShipping: PricingStep = (request, quote) =>
  request.express ? adjusted(quote, quote.cents + 1500, "express +15.00") : quote;

export const tax: PricingStep = (_request, quote) =>
  adjusted(quote, quote.cents + Math.floor((quote.cents * 23 + 50) / 100), "tax 23%");

/** Today's rules, in today's order. */
export function standard(): PricingStep[] {
  return [bulkDiscount, vipDiscount, coupon, expressShipping, tax];
}
