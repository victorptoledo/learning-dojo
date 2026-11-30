"""The built-in pricing rules. Each step takes the request and the quote so far and returns the
quote unchanged or adjusted."""

from collections.abc import Callable

from quote import Quote
from quote_request import QuoteRequest

type PricingStep = Callable[[QuoteRequest, Quote], Quote]


def bulk_discount(request: QuoteRequest, quote: Quote) -> Quote:
    if request.quantity < 10:
        return quote
    return quote.adjusted(quote.cents - quote.cents * 5 // 100, "bulk -5%")


def vip_discount(request: QuoteRequest, quote: Quote) -> Quote:
    if not request.vip:
        return quote
    return quote.adjusted(quote.cents - quote.cents * 10 // 100, "vip -10%")


def coupon(request: QuoteRequest, quote: Quote) -> Quote:
    if request.coupon != "SAVE5":
        return quote
    return quote.adjusted(max(0, quote.cents - 500), "coupon SAVE5")


def express_shipping(request: QuoteRequest, quote: Quote) -> Quote:
    if not request.express:
        return quote
    return quote.adjusted(quote.cents + 1500, "express +15.00")


def tax(request: QuoteRequest, quote: Quote) -> Quote:
    return quote.adjusted(quote.cents + (quote.cents * 23 + 50) // 100, "tax 23%")


def standard() -> list[PricingStep]:
    """Today's rules, in today's order."""
    return [bulk_discount, vip_discount, coupon, express_shipping, tax]
