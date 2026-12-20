---
from: python
status: draft
concept: "Cloud design patterns"
from_way: "A Django or FastAPI app that receives uploads, processes them in the view and calls other services inline."
native_way: "Named patterns at the system level: gateways and BFFs, pre-signed URLs, queued workers with 202 responses, and a checklist of performance antipatterns."
sensei_tip: "boto3's generate_presigned_url and generate_presigned_post (with a content-length-range condition) are valet keys; the POST form lets you cap the upload size."
---

| Python | Cloud pattern |
| --- | --- |
| `s3.generate_presigned_post(..., Conditions=[["content-length-range", 0, n]])` | valet key with a size limit |
| FastAPI returning `202` and a job URL, Celery or RQ workers | asynchronous request-reply, competing consumers |
| a payload in S3 and its key in the Celery task arguments | claim check |
| Django `select_related` / `prefetch_related` | fixing chatty I/O (N+1) |
| `.only(...)` / `.values(...)` | avoiding extraneous fetching |
| one module-level `httpx.Client` or `requests.Session` | avoiding improper instantiation |
