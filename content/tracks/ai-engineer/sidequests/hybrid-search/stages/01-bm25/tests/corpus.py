"""The help-centre chunks and a fake embedding model shared by every stage. No real model is called."""

from search import tokens

CHUNKS = {
    "refunds#1": "Refunds reach the original card within five working days.",
    "refunds#2": "Refunds over 100 EUR need the receipt and a photo of the item.",
    "refunds#3": "Refunds reach the original card within five working days!",
    "shipping#1": "Shipping is free for orders over 50 EUR.",
    "shipping#2": "Express shipping arrives the next working day.",
    "security#1": "Passwords must be rotated every 90 days.",
    "security#2": "Two-factor login protects the account when a password leaks.",
}

CONCEPTS = [
    {"refund", "refunds", "money", "card", "eur", "receipt", "paid"},
    {"shipping", "delivery", "arrives", "arrived", "parcel", "express", "orders"},
    {"password", "passwords", "login", "account", "factor", "leaks", "hacked"},
    {"days", "day", "working", "next", "week"},
]


def embed(text):
    """Counts the words of each concept: texts about the same thing point the same way."""
    words = tokens(text)
    return [float(sum(word in concept for word in words)) for concept in CONCEPTS]
