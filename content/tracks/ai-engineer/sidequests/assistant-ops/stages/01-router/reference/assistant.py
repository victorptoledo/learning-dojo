"""An assistant you can afford to run: routing, a latency budget, untrusted output and alerts. See README.md."""

from dataclasses import dataclass

# Dollars per million tokens: (input, output).
PRICES = {"small": (1.0, 5.0), "large": (5.0, 25.0)}
LONG_REQUEST = 2000


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int


@dataclass(frozen=True)
class Outcome:
    text: str
    route: str
    escalated: bool
    cost: float


def cost(model, reply):
    price_in, price_out = PRICES[model]
    return round((reply.input_tokens * price_in + reply.output_tokens * price_out) / 1_000_000, 6)


def route(text, classifier):
    if len(text) > LONG_REQUEST or "```" in text:
        return "large"
    return "large" if classifier(text) >= 0.5 else "small"


def answer(text, models, classifier, validate):
    chosen = route(text, classifier)
    reply = models[chosen](text)
    spent = cost(chosen, reply)
    if chosen == "small" and not validate(reply.text):
        reply = models["large"](text)
        spent = round(spent + cost("large", reply), 6)
        return Outcome(reply.text, "small", True, spent)
    return Outcome(reply.text, chosen, False, spent)


def compare(texts, models, classifier, validate):
    outcomes = [answer(t, models, classifier, validate) for t in texts]
    all_large = round(sum(cost("large", models["large"](t)) for t in texts), 6)
    spent = round(sum(o.cost for o in outcomes), 6)
    return {
        "requests": len(texts),
        "small": sum(1 for o in outcomes if o.route == "small"),
        "escalated": sum(1 for o in outcomes if o.escalated),
        "valid": sum(1 for o in outcomes if validate(o.text)),
        "cost": spent,
        "all_large_cost": all_large,
        "saving": round(1 - spent / all_large, 3) if all_large else 0.0,
    }
