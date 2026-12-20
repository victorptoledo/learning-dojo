---
from: javascript
status: draft
concept: "Cloud design patterns"
from_way: "An Express or Next.js server that handles uploads, heavy work and every client from one codebase."
native_way: "Named patterns at the system level: a BFF per client, gateways, pre-signed uploads from the browser, queued jobs and a review checklist of performance antipatterns."
sensei_tip: "With @aws-sdk/s3-request-presigner the browser uploads straight to S3; your API only signs. Next.js route handlers are often used as a BFF for the web client."
---

| JavaScript / Node.js | Cloud pattern |
| --- | --- |
| a Next.js or Express API dedicated to the web app | Backends for Frontends |
| `getSignedUrl(client, new PutObjectCommand(...), { expiresIn })` | valet key |
| BullMQ queues and workers | load levelling, competing consumers |
| `res.status(202).location(jobUrl)` | asynchronous request-reply |
| DataLoader batching in GraphQL resolvers | fixing chatty I/O |
| one shared `undici` Agent or Prisma client | avoiding improper instantiation |
