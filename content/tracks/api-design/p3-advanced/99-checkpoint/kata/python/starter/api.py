"""The first version, written in a hurry: the key travels in the query string, the export runs
inside the request (minutes, in production), and any partner can read any export."""

from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query
from problems import add_problem_handlers
from pydantic import BaseModel
from services import BackgroundJobs, Exporter, Partners, Ticker, WebhookSender


class ExportRequest(BaseModel):
    dataset: Literal["orders", "customers", "invoices"]
    format: Literal["csv", "ndjson"]


def create_app(
    partners: Partners,
    exporter: Exporter,
    jobs: BackgroundJobs,
    sender: WebhookSender,
    ticker: Ticker,
) -> FastAPI:
    # The contract is openapi.json, written by hand, so FastAPI does not generate one.
    app = FastAPI(openapi_url=None)
    add_problem_handlers(app)
    exports: dict[str, dict[str, str]] = {}

    @app.post("/exports")
    def create_export(
        request: ExportRequest, api_key: Annotated[str, Query(alias="apiKey")]
    ) -> dict[str, str]:
        if partners.authenticate(api_key) is None:
            raise HTTPException(401)
        export_id = f"exp_{len(exports) + 1}"
        result_url = exporter.run(export_id, request.dataset, request.format)
        exports[export_id] = {
            "id": export_id,
            "dataset": request.dataset,
            "format": request.format,
            "status": "SUCCEEDED",
            "resultUrl": result_url,
        }
        return exports[export_id]

    @app.get("/exports/{export_id}")
    def get_export(export_id: str) -> dict[str, str]:
        if export_id not in exports:
            raise HTTPException(404)
        return exports[export_id]

    return app
