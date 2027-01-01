"""Exports for partners: started with 202, polled on their status resource."""

from typing import Literal

from access import RateLimiter, Reader, Writer, add_partner_access
from exports import Exports
from fastapi import FastAPI, Response
from problems import add_problem_handlers
from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from services import BackgroundJobs, Exporter, Partners, Ticker, WebhookSender
from webhooks import WebhookPublisher

POLL_SECONDS = "5"


class ExportRequest(BaseModel):
    dataset: Literal["orders", "customers", "invoices"]
    format: Literal["csv", "ndjson"]


class ExportView(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, from_attributes=True)

    id: str
    dataset: str
    format: str
    status: str
    result_url: str | None
    error: dict[str, str] | None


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
    add_partner_access(app, partners, RateLimiter(ticker))
    exports = Exports(exporter, jobs, WebhookPublisher(sender, jobs, ticker))

    @app.post("/exports", status_code=202, response_model_exclude_none=True)
    def create_export(request: ExportRequest, response: Response, partner: Writer) -> ExportView:
        export = exports.start(partner, request.dataset, request.format)
        response.headers["Location"] = f"/exports/{export.id}"
        response.headers["Retry-After"] = POLL_SECONDS
        return ExportView.model_validate(export, by_name=True)

    @app.get("/exports/{export_id}", response_model_exclude_none=True)
    def get_export(export_id: str, response: Response, partner: Reader) -> ExportView:
        export = exports.find(partner, export_id)
        if export.status == "RUNNING":
            response.headers["Retry-After"] = POLL_SECONDS
        return ExportView.model_validate(export, by_name=True)

    return app
