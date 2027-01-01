"""The catalog as resources: the collection /products and one /products/{id} per product."""

from catalog import Product, ProductRequest, ProductStore
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def create_app(store: ProductStore) -> FastAPI:
    app = FastAPI()

    @app.exception_handler(RequestValidationError)
    def invalid_input(request: Request, error: RequestValidationError) -> JSONResponse:
        return JSONResponse({"error": "invalid input"}, status_code=400)

    @app.get("/products")
    def list_products(category: str | None = None) -> list[Product]:
        return store.all() if category is None else store.in_category(category)

    @app.get("/products/{product_id}")
    def get_product(product_id: int) -> Product:
        return _found(store.find(product_id))

    @app.post("/products", status_code=201)
    def create_product(body: ProductRequest, request: Request, response: Response) -> Product:
        product = store.create(body)
        location = request.url_for("get_product", product_id=product.id)
        response.headers["Location"] = str(location)
        return product

    @app.put("/products/{product_id}")
    def replace_product(product_id: int, body: ProductRequest) -> Product:
        return _found(store.replace(product_id, body))

    @app.delete("/products/{product_id}", status_code=204)
    def delete_product(product_id: int) -> None:
        if not store.delete(product_id):
            raise HTTPException(404)

    return app


def _found(product: Product | None) -> Product:
    if product is None:
        raise HTTPException(404)
    return product
