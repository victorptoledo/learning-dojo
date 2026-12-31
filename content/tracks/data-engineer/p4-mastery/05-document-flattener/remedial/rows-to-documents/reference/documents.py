from collections import defaultdict
from typing import Any

Row = dict[str, Any]


def _shown(review: Row) -> Row:
    return {name: review[name] for name in ("by", "stars", "text")}


def _summary(count: int, total: int, newest: list[Row]) -> Row:
    return {"count": count, "sum": total, "stars": round(total / count, 1) if count else None, "newest": newest}


def build(products: list[Row], shops: list[Row], reviews: list[Row], newest: int = 3) -> list[Row]:
    shop_by_id = {shop["id"]: {"_id": shop["id"], "name": shop["name"]} for shop in shops}
    reviews_of: defaultdict[str, list[Row]] = defaultdict(list)
    for review in sorted(reviews, key=lambda review: (review["written"], review["id"]), reverse=True):
        reviews_of[review["product_id"]].append(review)

    documents = []
    for product in products:
        own = reviews_of[product["id"]]
        shop = shop_by_id.get(product["shop_id"])
        documents.append(
            {
                "_id": product["id"],
                "name": product["name"],
                "cents": product["cents"],
                "shop": dict(shop) if shop else None,
                "reviews": _summary(len(own), sum(r["stars"] for r in own), [_shown(r) for r in own[:newest]]),
            }
        )
    return documents


def add_review(document: Row, review: Row, newest: int = 3) -> Row:
    old = document["reviews"]
    shown = [_shown(review), *old["newest"]][:newest]
    return document | {"reviews": _summary(old["count"] + 1, old["sum"] + review["stars"], shown)}


def renamed(documents: list[Row], shop: Row) -> list[str]:
    return [
        document["_id"]
        for document in documents
        if document["shop"] and document["shop"]["_id"] == shop["id"] and document["shop"]["name"] != shop["name"]
    ]
