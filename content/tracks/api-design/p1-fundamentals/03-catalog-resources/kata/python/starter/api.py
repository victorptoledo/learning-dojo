"""The catalog as it was first written: one POST per action, and always 200 OK."""

from typing import Any

from catalog import ProductRequest, ProductStore
from fastapi import FastAPI


def create_app(store: ProductStore) -> FastAPI:
    # TODO: replace these endpoints with the resources of the README.
    app = FastAPI()

    @app.post("/getProducts")
    def get_products() -> dict[str, Any]:
        return {"ok": True, "products": store.all()}

    @app.post("/getProduct")
    def get_product(body: dict[str, Any]) -> dict[str, Any]:
        product = store.find(body["id"])
        if product is None:
            return {"ok": False, "error": "no such product"}
        return {"ok": True, "product": product}

    @app.post("/createProduct")
    def create_product(request: ProductRequest) -> dict[str, Any]:
        return {"ok": True, "product": store.create(request)}

    @app.post("/updateProduct")
    def update_product(product_id: int, request: ProductRequest) -> dict[str, Any]:
        product = store.replace(product_id, request)
        return {"ok": product is not None, "product": product}

    @app.post("/deleteProduct")
    def delete_product(body: dict[str, Any]) -> dict[str, Any]:
        return {"ok": store.delete(body["id"])}

    return app
