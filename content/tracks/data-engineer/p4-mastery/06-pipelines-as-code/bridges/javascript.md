---
from: javascript
status: draft
concept: "CI/CD for data"
from_way: "Preview deployments for every pull request of a web app."
native_way: "Preview schemas for every pull request of a data project, built from production state."
sensei_tip: "A per-PR schema is the data version of a preview deployment: reviewers query it like they would click through a Vercel preview."
---

| Web habit | Data equivalent |
| --- | --- |
| preview deployment per PR | CI schema per PR |
| visual diff | data diff against production |
| feature flags | versioned models and aliases |
| rollback a deploy | swap back to the previous schema |
