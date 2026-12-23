---
from: python
status: draft
concept: "Log events with fields"
from_way: "logging.info(f\"paid {amount} for {order}\") with a text formatter."
native_way: "structlog, or a JSON formatter with extra=, writes fields; contextvars carries the request."
sensei_tip: "An f-string builds the text even when the level is off, and it destroys the constant message. Pass values as fields."
---

| Python world | Structured logging |
| --- | --- |
| f-string | constant message and fields |
| Formatter | JSON renderer |
| contextvars | request context |
| logging.exception | an error with its stack trace |
