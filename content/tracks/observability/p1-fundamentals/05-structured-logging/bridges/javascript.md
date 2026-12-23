---
from: javascript
status: draft
concept: "Log events with fields"
from_way: "console.log('paid', order), printed as whatever util.inspect decides."
native_way: "pino writes one JSON object per line, and AsyncLocalStorage carries the trace ID."
sensei_tip: "Do not log the req object: it holds cookies and the Authorization header. Choose fields, and set pino's redact paths as well."
---

| JavaScript world | Structured logging |
| --- | --- |
| console.log(object) | log.info({ fields }, 'message') |
| pino redact | redaction at the exit |
| AsyncLocalStorage | request context |
| morgan access lines | one wide event per request |
