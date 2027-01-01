"""Exports as long-running operations: created running, finished by a background job."""

import itertools
from dataclasses import dataclass, replace
from typing import Literal

from problems import TYPES, ExportNotFound
from services import BackgroundJobs, Exporter, ExportFailed, Partner
from webhooks import WebhookPublisher


@dataclass(frozen=True)
class Export:
    id: str
    partner: Partner
    dataset: str
    format: str
    status: Literal["RUNNING", "SUCCEEDED", "FAILED"] = "RUNNING"
    result_url: str | None = None
    error: dict[str, str] | None = None


class Exports:
    def __init__(
        self, exporter: Exporter, jobs: BackgroundJobs, webhooks: WebhookPublisher
    ) -> None:
        self._exporter = exporter
        self._jobs = jobs
        self._webhooks = webhooks
        self._exports: dict[str, Export] = {}
        self._ids = itertools.count(1)

    def start(self, partner: Partner, dataset: str, format: str) -> Export:
        export = Export(f"exp_{next(self._ids)}", partner, dataset, format)
        self._exports[export.id] = export
        self._jobs.submit(lambda: self._finish(export))
        return export

    def find(self, partner: Partner, export_id: str) -> Export:
        """The partner's own export; someone else's is as unknown as one that does not exist."""
        export = self._exports.get(export_id)
        if export is None or export.partner.id != partner.id:
            raise ExportNotFound(export_id)
        return export

    def _finish(self, export: Export) -> None:
        data = {"exportId": export.id}
        try:
            url = self._exporter.run(export.id, export.dataset, export.format)
            done = replace(export, status="SUCCEEDED", result_url=url)
            data |= {"status": done.status, "resultUrl": url}
        except ExportFailed as failure:
            error = {
                "type": TYPES + "export-failed",
                "title": "Export failed",
                "detail": str(failure),
            }
            done = replace(export, status="FAILED", error=error)
            data |= {"status": done.status}
        self._exports[export.id] = done
        self._webhooks.publish(export.partner, f"export.{done.status.lower()}", data)
