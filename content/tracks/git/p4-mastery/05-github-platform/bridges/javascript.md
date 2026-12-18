---
from: javascript
status: draft
concept: "Working on GitHub"
from_way: "npm scripts run locally and a deploy from a laptop."
native_way: "Actions that install with npm ci, test across Node versions, publish with provenance and deploy Pages or previews."
sensei_tip: "npm publish --provenance in a workflow with id-token: write links the package to the exact commit and workflow run that built it."
---

| Node.js habit | GitHub |
| --- | --- |
| `npm test` before pushing | a `pull_request` workflow |
| `.nvmrc` versions | `strategy.matrix.node-version` |
| `npm publish` from a laptop | publish from a release workflow with provenance |
| Netlify or Vercel for a static site | GitHub Pages |
| `npm audit` | Dependabot |
